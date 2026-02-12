from setuptools import setup, find_packages

setup(
    name="g1-print-pipeline",
    version="0.1.0",
    description="3D print optimization toolkit: FEM analysis, ML material selection, advanced slicing",
    author="Khaled Elmajed",
    author_email="",
    url="https://github.com/2233morpheus/print-pipeline",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "trimesh>=4.0.0",
        "manifold3d>=2.0.0",
        "numpy>=1.24.0",
        "scipy>=1.10.0",
        "scikit-image>=0.21.0",
        "matplotlib>=3.7.0",
        "Pillow>=10.0.0",
    ],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Manufacturing",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering",
    ],
)
