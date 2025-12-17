"""
Group 19, Assignment 1, Q1

This script extracts isocontours from a 2D VTKImageData file and saves the
result as a vtkPolyData file.
"""

import argparse
import os

import numpy as np
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkLine, vtkPolyData
from vtkmodules.vtkIOXML import vtkXMLImageDataReader, vtkXMLPolyDataWriter


def load_data(filename):
    """Loads VTKImageData from a .vti file."""
    reader = vtkXMLImageDataReader()
    reader.SetFileName(filename)
    reader.Update()
    return reader.GetOutput()


def interpolate(p1, p2, v1, v2, isovalue):
    """Linear interpolation to find the isocontour intersection point."""
    if v1 == v2:
        return None  # No valid interpolation
    t = (isovalue - v1) / (v2 - v1)
    if t <= 0 or t >= 1:
        return None  # Intersection point is outside the edge
    result = (1 - t) * np.array(p1) + t * np.array(p2)
    return result


def extract_isocontour(image_data, iso_val):
    """Extracts isocontour from 2D VTKImageData and returns a vtkPolyData object."""
    points = vtkPoints()  # To store the contour segment endpoints
    lines = vtkCellArray()  # To store the line segments

    # Get the total number of cells in the image data
    no_cells = image_data.GetNumberOfCells()

    for i in range(no_cells):
        cell = image_data.GetCell(i)  ## cell index = i

        # print(
        #     f"Cell type is: {vtk.vtkCellTypes.GetClassNameFromTypeId(cell.GetCellType())}"
        # )
        # Running above line of code reveals that the Cell type is vtkPixel.
        # As mentioned in VTK Textbook, the correct counter clock-wise order is
        # thus, 0 -> 1 -> 3 -> 2 starting from the bottom-left corner of a cell.

        # Query the 4 corner points of the cell in counter-clockwise order.
        pid1 = cell.GetPointId(0)
        pid2 = cell.GetPointId(1)
        pid3 = cell.GetPointId(3)
        pid4 = cell.GetPointId(2)

        # Get values at each vertex
        data_arr = image_data.GetPointData().GetArray("Pressure")  # First Get the array
        val1 = data_arr.GetTuple1(pid1)
        val2 = data_arr.GetTuple1(pid2)
        val3 = data_arr.GetTuple1(pid3)
        val4 = data_arr.GetTuple1(pid4)

        # Interpolate along all 4 edges to obtain intersections.
        isocontour_pts = [
            interpolate(
                image_data.GetPoint(pid1),
                image_data.GetPoint(pid2),
                val1,
                val2,
                iso_val,
            ),
            interpolate(
                image_data.GetPoint(pid2),
                image_data.GetPoint(pid3),
                val2,
                val3,
                iso_val,
            ),
            interpolate(
                image_data.GetPoint(pid3),
                image_data.GetPoint(pid4),
                val3,
                val4,
                iso_val,
            ),
            interpolate(
                image_data.GetPoint(pid4),
                image_data.GetPoint(pid1),
                val4,
                val1,
                iso_val,
            ),
        ]

        # Filter out None values
        edge_pts = [pt for pt in isocontour_pts if pt is not None]

        # Create the line segments following the strategy mentioned in the
        # question. No ambiguous cases are handled. We know that either 0, 2 or
        # 4 interpolated points will be found.

        # If two interpolated points are found, create a line segment
        if len(edge_pts) >= 2:
            id0 = points.InsertNextPoint(edge_pts[0])
            id1 = points.InsertNextPoint(edge_pts[1])
            line = vtkLine()
            line.GetPointIds().SetId(0, id0)
            line.GetPointIds().SetId(1, id1)
            lines.InsertNextCell(line)

        # IF four interpolated points are found, create the second line segment
        if len(edge_pts) == 4:
            id0 = points.InsertNextPoint(edge_pts[2])
            id1 = points.InsertNextPoint(edge_pts[3])
            line = vtkLine()
            line.GetPointIds().SetId(0, id0)
            line.GetPointIds().SetId(1, id1)
            lines.InsertNextCell(line)

    # Create vtkPolyData object to store the contour
    contour = vtkPolyData()
    contour.SetPoints(points)
    contour.SetLines(lines)
    return contour


def save_output(contour, out_file):
    """Writes vtkPolyData to the given output filepath .vtp file."""
    # Create the necessary folder in the path if it does not exist
    os.makedirs(os.path.dirname(out_file), exist_ok=True)

    writer = vtkXMLPolyDataWriter()
    writer.SetFileName(out_file)
    writer.SetInputData(contour)
    writer.Write()


if __name__ == "__main__":
    # Process Input Arguments
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--inp", type=str, required=True, help="Path to the input 2D .vti file"
    )
    parser.add_argument(
        "--isovalue", type=float, required=True, help="Isovalue for contour extraction"
    )
    parser.add_argument(
        "--out", type=str, required=True, help="Path to the output .vtp file"
    )

    args = parser.parse_args()

    inp_file = args.inp
    isoval = args.isovalue
    out_file = args.out

    # Load data, extract isocontour, and save output using respective functions
    image_data = load_data(inp_file)
    print(f"Data successfully read from {inp_file}")

    contour = extract_isocontour(image_data, isoval)
    print("Isocontour successfully extracted.")

    save_output(contour, out_file)
    print(f"Isocontour successfully saved to {out_file}")
