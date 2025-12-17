# CS661 Assignment 1

## Group 19

| Name                  | Roll No. |
| --------------------- | -------- |
| Kartik Anant Kulkarni | 210493   |
| Abhijeet Agarwal      | 210025   |

## Platform and Environment

The code in this assignment has been created and tested using the following setup:

- Hardware: Apple M2 Pro (16 GB RAM)
- Python Version: `Python 3.11.10`
- External Libraries: `vtk==9.4.1`
- ParaView: `5.13.2`

## How to Run?

1. Place the input dataset files into the `./Data/` directory.
2. Open a new terminal and `cd` to the current directory.
3. Run the Python Script `q1.py` for testing Question 1 and `q2.py` for
   Question 2 using the correct python environment setup as mentioned above and
   the following instructions below.

### Question 1

`q1.py` extracts isocontours from a 2D VTKImageData file and saves the result as a vtkPolyData file.

Usage: `python q1.py --inp <path/to/input.vti> --isovalue <isovalue> --out <path/to/output.vtp>`

Arguments:

- `--inp`: Path to the input 2D VTKImageData (.vti) file (required).
- `--isovalue`: The isovalue for contour extraction (required).
- `--out`: Path to the output vtkPolyData (.vtp) file (required).

Example: `python q1.py --inp ./Data/Isabel_2D.vti --isovalue 500 --out ./Output/q1.vtp`

### Question 2

`q2.py` performs volume rendering of a 3D VTI file using VTK with optional Phong shading and adjustable camera view.

Usage: `python q2.py --input </path/to/input.vti> --phongshading [yes|no] --view [front|back]`

Arguments:

- `--input`: Path to the input 3D .vti file (required).
- `--phongshading`: Enable Phong shading (yes or no). Default is "no".
- `--view`: Set the camera view to front or back. Default is "front".

Example: `python q2.py --input ./Data/Isabel_3D.vti --phongshading yes --view back`

## References

1. Course Lecture Slides and VTK Examples
2. VTK User Manual, 11th Edition
3. VTK Textbook, Edition 4.1
