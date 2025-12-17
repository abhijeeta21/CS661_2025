"""
Group 19, Assignment 1, Q2

This script performs volume rendering of a 3D VTI file using VTK with optional
Phong shading and adjustable camera view.
"""

import argparse
from code import interact

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkFiltersModeling import vtkOutlineFilter
from vtkmodules.vtkIOXML import vtkXMLImageDataReader
from vtkmodules.vtkRenderingCore import (
    vtkActor,
    vtkColorTransferFunction,
    vtkPolyDataMapper,
    vtkRenderWindow,
    vtkRenderWindowInteractor,
    vtkRenderer,
    vtkVolume,
    vtkVolumeProperty,
)
from vtkmodules.vtkRenderingVolumeOpenGL2 import vtkSmartVolumeMapper
import vtkmodules.vtkInteractionStyle
import vtkmodules.vtkRenderingFreeType
import vtkmodules.vtkRenderingOpenGL2


def load_data_reader(filepath):
    """Loads VTKImageData from a .vti file."""
    reader = vtkXMLImageDataReader()
    reader.SetFileName(filepath)
    reader.Update()
    return reader


def create_color_tf():
    """Creates a color transfer function for volume rendering using given parameters."""
    ctf = vtkColorTransferFunction()

    # (Value, R, G, B)
    ctf.AddRGBPoint(-4931.54, 0, 1, 1)
    ctf.AddRGBPoint(-2508.95, 0, 0, 1)
    ctf.AddRGBPoint(-1873.9, 0, 0, 0.5)
    ctf.AddRGBPoint(-1027.16, 1, 0, 0)
    ctf.AddRGBPoint(-298.031, 1, 0.4, 0)
    ctf.AddRGBPoint(2594.97, 1, 1, 0)

    return ctf


def create_opacity_tf():
    """Creates an opacity transfer function for volume rendering using given parameters."""
    otf = vtkPiecewiseFunction()

    # (Value, Opacity)
    otf.AddPoint(-4931.54, 1.0)
    otf.AddPoint(101.815, 0.002)
    otf.AddPoint(2594.97, 0.0)

    return otf


def create_volume(reader, use_phong):
    """Create a Volume Mapper, Volume Property, and Volume"""
    # Create Mapper
    vol_mapper = vtkSmartVolumeMapper()
    vol_mapper.SetInputConnection(reader.GetOutputPort())

    # Add Properties
    vol_prop = vtkVolumeProperty()
    if use_phong:
        vol_prop.ShadeOn()
        vol_prop.SetAmbient(0.5)
        vol_prop.SetDiffuse(0.5)
        vol_prop.SetSpecular(0.5)
    vol_prop.SetScalarOpacity(create_opacity_tf())
    vol_prop.SetColor(create_color_tf())

    # Create Volume
    vol = vtkVolume()
    vol.SetMapper(vol_mapper)
    vol.SetProperty(vol_prop)

    return vol


def create_out_actor(reader):
    """Create an outline filter for the given reader"""
    out_filter = vtkOutlineFilter()
    out_filter.SetInputConnection(reader.GetOutputPort())

    out_mapper = vtkPolyDataMapper()
    out_mapper.SetInputConnection(out_filter.GetOutputPort())

    out_actor = vtkActor()
    out_actor.SetMapper(out_mapper)
    out_actor.GetProperty().SetColor(0, 0, 0)

    return out_actor


def create_renderer(reader, vol, out_actor, front):
    """Create Renderer with Volume, Outline Actor, and Camera"""
    renderer = vtkRenderer()

    renderer.AddVolume(vol)
    renderer.AddActor(out_actor)
    renderer.SetBackground(1, 1, 1)  # White Background

    # Set Camera Position and Orientation
    (x_min, x_max, y_min, y_max, z_min, z_max) = reader.GetOutput().GetBounds()

    cam = renderer.GetActiveCamera()
    if front:
        cam.SetPosition((x_min + x_max) / 2, (y_min + y_max) / 2, -686.8350735287)
    else:
        cam.SetPosition((x_min + x_max) / 2, (y_min + y_max) / 2, 711.3350735286666)

    cam.SetFocalPoint((x_min + x_max) / 2, (y_min + y_max) / 2, (z_min + z_max) / 2)
    cam.SetViewUp(0, 1, 0)

    return renderer


def create_window_interactor(renderer):
    """Create a Render Window and Interactor"""
    window = vtkRenderWindow()
    window.SetSize(1000, 1000)
    window.AddRenderer(renderer)

    interactor = vtkRenderWindowInteractor()
    interactor.SetRenderWindow(window)

    return window, interactor


def initialise(args):
    """Initialise the Volume Rendering Pipeline by calling appropriate functions."""
    inp_path = args.input
    use_phong = args.phongshading.lower() == "yes"
    front = args.view.lower() == "front"

    reader = load_data_reader(inp_path)  # Create a Data Reader
    vol = create_volume(reader, use_phong)  # Create a Volume
    out_actor = create_out_actor(reader)  # Create outline filter for the reader
    renderer = create_renderer(reader, vol, out_actor, front)  # Create a Renderer
    return create_window_interactor(renderer)


if __name__ == "__main__":
    # Process Input Arguments
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Path to the input 3D .vti file",
    )
    parser.add_argument(
        "--phongshading",
        type=str,
        choices=["yes", "no"],
        default="no",
        help="Enable Phong shading (yes or no)",
    )
    parser.add_argument(
        "--view",
        type=str,
        choices=["front", "back"],
        default="front",
        help="Front View or Back View (front or back)",
    )

    args = parser.parse_args()
    window, interactor = initialise(args)
    window.Render()

    # Print default camera coordinates and orientation, to hardcode the z-position
    # of the camera correspondingly for the 'front' view
    # camera = renderer.GetActiveCamera()
    # print("Default Camera Position:", camera.GetPosition()) # (124.5, 124.5, 711.3350735286666)
    # print("Default Camera Focal Point:", camera.GetFocalPoint()) # (124.5, 124.5, 24.5)
    # print("Default Camera View Up:", camera.GetViewUp()) # (0.0, 1.0, 0.0)

    interactor.Start()
