> Big Data Visual Analytics, CS661

##### _April 13th, 2025_

# Assignment 3 - Particle Tracing in Steady Flow Field

## Group 19

| Name                  | Roll No. |
| --------------------- | -------- |
| Kartik Anant Kulkarni | 210493   |
| Abhijeet Agarwal      | 210025   |

## Platform and Environment

The code in this assignment has been created and tested using the following setup:

- Hardware: Apple M2 Pro (16 GB RAM)
- Python Version: `Python 3.13.3` (Miniconda - `conda 24.7.1`)
- Key External Libraries: `vtk==9.4.1`
- ParaView: `5.13.2`
- Full environment description is available in `./environment.yml`

## Brief Description

The Python script `streamline.py` traces the full path of a streamline in a 3D vector field using the 4th-order Runge-Kutta method, given a seed point. Although the generated `streamline.vtp` file can be visualised using `ParaView`, the option to create a supporting interactive visualisation is also provided which renders using VTK itself.

## How to Run?

1. Open a terminal and `cd` to this directory.
2. Create a conda environment using

   ```bash
   conda env create -f environment.yml
   ```

   **Please note**: If there is a version unavailability of some package while testing on a different architecture, simply create a fresh environment and install vtk as follows:

   ```bash
   conda create --name CS661 python=3.13
   conda activate CS661
   conda install vtk
   ```

3. Activate the environment

   ```bash
   conda activate CS661
   ```

4. Ensure that `tornado3d_vector.vti` is placed in the `./data/` directory.

5. Run the python script `./streamline.py` with the seed, using the executable parameters from the guide below. An example:

   ```bash
   python streamline.py 0 0 7 --step_size 0.05 --max_steps 1000 --visualise
   ```

   **Please note**: On creation of a new environment, the first run of the python script may take some time (~1 or 2 minutes) as the newly installed packages are extracted, compiled (if required) and configured. In case it is taking longer, please abort the execution with `Ctrl/Cmd + C` and try running the command again. Once the environment is succeessfully initialised, subsequent runs should work very fast.

### Executable Parameters

```
usage: streamline.py [-h] [--step_size STEP_SIZE] [--max_steps MAX_STEPS] [--visualise] x y z

positional arguments:
  x                     x coordinate of the seed point
  y                     y coordinate of the seed point
  z                     z coordinate of the seed point

options:
  -h, --help            show this help message and exit
  --step_size STEP_SIZE
                        Step size for integration (Default value is 0.05)
  --max_steps MAX_STEPS
                        Maximum number of integration steps (Default value is 1000)
  --visualise           Visualise streamline
```

### References

1. Course Lecture Slides and VTK Examples
2. VTK User Manual, 11th Edition
3. VTK Textbook, Edition 4.1
