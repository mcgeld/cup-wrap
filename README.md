---
title: Conical Frustum Template Generator (Cup Wrap)
status: active
tags: [FastAPI, Python, SVG, Geometry]
vision: "Provides the necessary geometry to generate a flat template (frustum layout) for wrapping conical containers."
---

# `cup-wrap`

`cup-wrap` is a focused backend service for calculating and generating the precise 2D template required to wrap a conical frustum (like a cup, cone, or lamp shade). It exposes a clean API interface for geometric input, enabling users to automatically obtain the dimensions needed for manufacturing or crafting.

---

## Description

This project utilizes advanced geometric calculations to transform three inputs—Top Circumference (`Ctop`), Bottom Circumference (`Cbot`), and Slant Height (`s`)—into a set of arc segment parameters. These parameters define the exact shape of the flat material needed to perfectly wrap the 3D conical object, minimizing material waste and ensuring a perfect fit.

The core logic is implemented in Python using FastAPI for quick deployment and robust data validation via Pydantic. The resulting geometric parameters are designed to be consumed by an external rendering pipeline (likely SVG generation, hinted by the `make_svg` function).

## Tech Stack

| Technology | Purpose |
| :--- | :--- |
| **Python 3.x** | Core language environment. |
| **FastAPI** | High-performance ASGI framework for serving the API endpoints. |
| **Pydantic** | Data validation and serialization for structured parameter input. |
| **Geometry/Math** | Custom functions for complex trigonometric and arc segment calculations. |
| **SVG (Inferred)** | Target output format for the geometric template. |

## Setup/Installation

This project requires Python 3.7+ and standard dependency management.

1.  **Clone the Repository:**
    ```bash
    git clone [repository-url] cup-wrap
    cd cup-wrap
    ```

2.  **Install Dependencies:**
    The service requires `fastapi` and `uvicorn` (for the server).
    ```bash
    pip install fastapi pydantic uvicorn
    ```

3.  **Run the Server:**
    Start the application using Uvicorn:
    ```bash
    uvicorn main:app --reload
    ```
    The service will typically be accessible at `http://127.0.0.1:8000`. API documentation (Swagger UI) is automatically available at the `/docs` endpoint.