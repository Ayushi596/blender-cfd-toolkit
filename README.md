# CFD Geometry Toolkit for Blender

The CFD Geometry Toolkit is a Blender add-on designed to bridge the gap between 3D modeling and OpenFOAM simulation. It automates the tedious mesh preprocessing steps and generates the full OpenFOAM case directory structure directly from the Blender interface.

---

# The Problem
Standard CFD workflows often require switching between multiple tools to clean geometry and manually writing complex dictionary files. This process is repetitive and prone to syntax errors.

This toolkit automates:

Mesh Preparation: One-click cleaning and manifold checks.

Directory Setup: Creating the 0/, constant/, and system/ folders.

Dictionary Generation: Writing blockMeshDict, controlDict, and solver schemes.

---

### Problem Statement

Traditional CFD workflows require:

1. Creating geometry in CAD software
2. Exporting mesh
3. Manually writing OpenFOAM dictionaries
4. Building case folders
5. Running blockMesh

This process is repetitive and error-prone.

CFD Toolkit automates these steps by:

• Generating geometry inside Blender  
• Performing mesh preparation  
• Exporting OpenFOAM dictionaries automatically  

---

# Features


## Mesh Preparation & Analysis

### Clean Mesh: 
Removes duplicate vertices and loose geometry to ensure a "watertight" model.

### Non-Manifold Check:
Highlights problematic edges that would typically cause a CFD solver to crash.

### Auto-Triangulate: 
Converts geometry to triangles for better compatibility with OpenFOAM’s triSurface requirements.

### Volume & Stats:
Real-time calculation of mesh volume and vertex/face counts.



## OpenFOAM Orchestration

### Automatic Case Creation: 
Generates a complete OpenFOAM case hierarchy with a single click.

### Dynamic blockMeshDict: 
Automatically calculates bounding box coordinates and writes the vertices and blocks based on user-defined cell resolution.

### Unit Scaling: 
Built-in conversion from mm to meters to ensure correct physical dimensions in the simulation.



## One-Click Pipeline
The "Prepare Full CFD Case" feature runs a sequence of cleaning, scaling, and exporting, resulting in a ready-to-run simulation folder.

---

# Installation

## Method 1 — Direct Install

1. Open Blender
2. Edit → Preferences → Add-ons
3. Click Install
4. Select addon `.py` file
5. Enable the add-on

---

# How to Use

After enabling:

Open:

```
View3D → Sidebar → Toolkit Panel
```

---

# Project Structure

blender_cfd_toolkit/
├── cfd_toolkit.py       # Main Python Add-on Script
├── LICENSE              # MIT License
└── README.md            # Project Documentation

---

# Technologies Used

- Python
- Blender Python API (bpy)
- OpenFOAM

---

# Design Decisions

• Bounding-box based collision check → faster than mesh-level checks  
• Separate collections → better scene management  
• Automatic case structure → reduces setup time  
• Dictionary generation → avoids manual errors  

---

# Example Use Cases

• Educational CFD experiments  
• Rapid mesh prototyping  
• Classroom demonstrations  
• Beginner OpenFOAM users  
• Preprocessing small test domains  

---

# Limitations

- Designed for simple structured meshes only
- Not intended for complex industrial geometries
- blockMesh only (no snappyHexMesh support)

---

# Future Improvements

- STL export support
- snappyHexMesh generation
- Boundary condition UI
- Parameterized geometry primitives
- Simulation execution inside Blender

---

# Requirements

- Blender 3.x or later
- Python 3.x
- OpenFOAM (for simulation)

---

# License

This project is licensed under the MIT License - see the LICENSE file for details.