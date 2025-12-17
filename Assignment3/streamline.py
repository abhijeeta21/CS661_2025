"""
Group 19, Assignment 3, Particle Tracing in Steady Flow Field

This script traces the full path of a streamline in a 3D vector field using the
4th-order Runge-Kutta method, given a seed point. Although the generated
streamline.vtp file can be visualised using ParaView, a supporting interactive
visualisation is also provided which renders using VTK.
"""

import argparse
import numpy as np

# Use the new vtkmodules organisation of VTK
import vtkmodules.all as vtk
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkPolyLine, vtkCellArray
from vtkmodules.vtkFiltersCore import vtkProbeFilter
from vtkmodules.vtkIOXML import vtkXMLImageDataReader, vtkXMLPolyDataWriter
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkPolyDataMapper,
    vtkRenderer,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
)


# Function to get the velocity vector at a given position using vtkProbeFilter
def get_field(pos, pf, seed_polydata, points):
    points.SetPoint(0, pos)
    seed_polydata.Modified()  # Use VTK's lazy-update mechanism
    pf.Update()  # Update the probe filter with the new seed point (reuse object)

    output = pf.GetOutput()
    vectors = output.GetPointData().GetVectors()

    # Error Check
    if vectors is None or vectors.GetNumberOfTuples() == 0:
        return np.array([0.0, 0.0, 0.0])

    return np.array(vectors.GetTuple3(0))


# Function to perform a single RK4 step and compute the next position
def rk4_step(pos, h, pf, seed_polydata, points):
    a = h * get_field(pos, pf, seed_polydata, points)
    b = h * get_field(pos + 0.5 * a, pf, seed_polydata, points)
    c = h * get_field(pos + 0.5 * b, pf, seed_polydata, points)
    d = h * get_field(pos + c, pf, seed_polydata, points)
    return pos + (a + 2 * b + 2 * c + d) / 6.0


# Function to generate a streamline from a seed point by RK4 integration.
def get_streamline(seed, step_size, max_steps, bounds, pf):
    streamline = []
    pos = np.array(seed)

    pts = vtkPoints()
    pts.SetNumberOfPoints(1)
    pts.InsertPoint(0, pos)

    seed_polydata = vtkPolyData()
    seed_polydata.SetPoints(pts)

    pf.SetInputData(seed_polydata)

    for _ in range(max_steps):
        # Check if the position is within the bounds
        if not (
            bounds[0] <= pos[0] <= bounds[1]
            and bounds[2] <= pos[1] <= bounds[3]
            and bounds[4] <= pos[2] <= bounds[5]
        ):
            break
        streamline.append(pos.copy())

        # Perform RK4 step
        pos = rk4_step(pos, step_size, pf, seed_polydata, pts)

    return streamline


# Function to convert a list of points to a vtkPolyData object for outputting
# to a vtp file
def conv_to_polydata(points_list):
    pts = vtkPoints()
    line = vtkPolyLine()
    line.GetPointIds().SetNumberOfIds(len(points_list))

    for i, pt in enumerate(points_list):
        pts.InsertNextPoint(pt)
        line.GetPointIds().SetId(i, i)

    cells = vtkCellArray()
    cells.InsertNextCell(line)

    polydata = vtkPolyData()
    polydata.SetPoints(pts)
    polydata.SetLines(cells)

    return polydata


# Function to run the streamline tracing and write to a vtp file. Both forward
# and reverse directions are traced.
def run_code(seed, step_size=0.05, max_steps=1000):
    # Load vector field
    r = vtkXMLImageDataReader()
    r.SetFileName("./data/tornado3d_vector.vti")
    r.Update()
    data = r.GetOutput()
    bounds = data.GetBounds()

    # Set up interpolator
    pf = vtkProbeFilter()
    pf.SetSourceData(data)

    # Perform Input Validation
    if not (
        bounds[0] <= seed[0] <= bounds[1]
        and bounds[2] <= seed[1] <= bounds[3]
        and bounds[4] <= seed[2] <= bounds[5]
    ):
        print("Seed point is outside the data bounds. Please check the input.")
        print("Data Bounds: ", bounds)
        exit(1)

    # Trace forward and backward streamlines
    fwd = get_streamline(seed, step_size, max_steps, bounds, pf)
    bwd = get_streamline(seed, -1.0 * step_size, max_steps, bounds, pf)
    bwd.reverse()  # for maintaining continuity

    all_pts = bwd + [seed] + fwd
    polydata = conv_to_polydata(all_pts)

    # Write to the output file
    w = vtkXMLPolyDataWriter()
    w.SetFileName("streamline.vtp")
    w.SetInputData(polydata)
    w.Write()

    print("Streamline written to ./streamline.vtp")


# Helper Function to visualise the streamline using VTK
def visualize_streamline(polydata):
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputData(polydata)

    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    actor.GetProperty().SetColor(10.0 / 256, 177.0 / 256, 9.0 / 256)  # Green
    actor.GetProperty().SetLineWidth(3)

    renderer = vtk.vtkRenderer()
    renderer.AddActor(actor)
    renderer.SetBackground(1, 1, 1)  # White

    render_window = vtk.vtkRenderWindow()
    render_window.AddRenderer(renderer)
    render_window.SetSize(1200, 1200)

    interactor = vtk.vtkRenderWindowInteractor()
    interactor.SetRenderWindow(render_window)

    render_window.Render()
    interactor.Start()


if __name__ == "__main__":
    # Parse Input Arguments
    parser = argparse.ArgumentParser(
        description="Trace a 3D streamline using RK4 integration."
    )
    parser.add_argument("x", type=float, help="x coordinate of the seed point")
    parser.add_argument("y", type=float, help="y coordinate of the seed point")
    parser.add_argument("z", type=float, help="z coordinate of the seed point")
    parser.add_argument(
        "--step_size", type=float, default=0.05, help="Step size for integration"
    )
    parser.add_argument(
        "--max_steps",
        type=int,
        default=1000,
        help="Maximum number of integration steps",
    )
    parser.add_argument("--visualise", action="store_true", help="Visualise streamline")
    args = parser.parse_args()

    s = [args.x, args.y, args.z]
    step = args.step_size
    mx_step = args.max_steps

    # Compute and save the streamline
    run_code(s, step, mx_step)

    # Visualise the streamline if requested
    if args.visualise:
        polydata = vtk.vtkXMLPolyDataReader()
        polydata.SetFileName("streamline.vtp")
        polydata.Update()
        visualize_streamline(polydata.GetOutput())
