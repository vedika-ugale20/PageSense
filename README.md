
# PageSense – Intelligent Virtual Memory Management

An interactive Operating Systems project that simulates virtual memory management and compares different page replacement algorithms.

## Overview

PageSense is a Python-based virtual memory simulator designed to demonstrate how operating systems manage limited physical memory using page replacement techniques.

It provides an interactive Streamlit dashboard to visualize page faults, page hits, memory states and algorithm performance.

## Algorithms Implemented

- FIFO (First In First Out)
- LRU (Least Recently Used)
- Optimal Page Replacement
- PageSense (Workload-Aware Policy)
- WSA (Working Set Approximation)

## Key Features

- Interactive virtual memory simulation
- Multiple workload patterns
- Configurable physical memory frames
- Step-by-step memory reference trace
- Page hit and page fault analysis
- Algorithm performance comparison
- Belady's Anomaly demonstration
- Custom workload experimentation
- Performance visualization and charts

## Technologies Used

- Python
- Streamlit
- Pandas
- Plotly
- Jupyter Notebook
- Google Colab

## Project Scope

PageSense is an educational user-space simulator. It models page replacement decisions and does not modify the operating system kernel or manage actual physical RAM.

## How to Run

Install the dependencies:

```bash
pip install streamlit pandas plotly
```

Run the Streamlit application:

```bash
streamlit run app.py
```

Note: Ensure the application file is named app.py and is present in the project directory.

## Project Documentation

Refer to the uploaded project explanation document for detailed concepts, algorithms, experiments and viva preparation.

## Author

Vedika Ugale

Operating Systems – Academic Project
Vishwakarma Institute of Technology
