# Median Simulator

[Run in your browser](https://pubino.github.io/median-sim/).

Compare the centroid, coordinatewise median, and ten Weiszfeld iterations for the
same sample. The seed reproduces the Java radial sample and normalization. Use
the slider to inspect one iteration or play the full sequence. When an iterate
lands on a sample point, the browser uses the modified Weiszfeld rule, including
the single-point case. [Vardi and Zhang (2000)](https://pmc.ncbi.nlm.nih.gov/articles/PMC26449/)

Part of [Prof. Robert Vanderbei's Java Applications](https://pubino.github.io/vanderbei-apps#median-sim).

An interactive Java application for visualizing the Weiszfeld algorithm for computing the geometric median. Originally developed by Professor Robert Vanderbei, Princeton University (1997).

## Overview

This educational tool allows users to:
- Generate random point sets with Cauchy distribution
- Visualize three different "center" concepts: centroid, component-wise median, and geometric median
- Watch the Weiszfeld algorithm converge iteratively to the geometric median

## Features

- **Random Point Generation**: Creates n random points using Cauchy distribution (heavy tails)
- **Animated Convergence**: Watch the Weiszfeld algorithm iterate toward the solution
- **Multiple Center Types**: Compare centroid, median, and geometric median visually
- **Line Visualization**: Lines from each point to the current Weiszfeld estimate

## Requirements

- Java 14+ (for running the JAR)
- Java 14+ with `jpackage` (for building macOS app bundle)

## Building

```bash
# Build the JAR file
make jar

# Build macOS .app bundle (unsigned)
make app
```

## Running

```bash
# Run the JAR
make run

# Or run directly
java -jar dist/MedianSim.jar
```

## Usage

1. Enter the number of points (n) in the text field
2. Click **Mediate** to:
   - Generate n random points
   - Compute the centroid and component-wise median
   - Animate the Weiszfeld algorithm convergence
3. Repeat to generate new random configurations

## Visual Indicators

- **Red circles**: Random data points
- **Blue circle**: Centroid (arithmetic mean of coordinates)
- **Orange circle**: Component-wise median (median of x's, median of y's)
- **Green circle**: Geometric median (Weiszfeld solution)
- **Black lines**: Connections from each point to current Weiszfeld estimate

## Project Structure

```
median-sim/
├── median/
│   └── Median.java         # Main app, Point class, MedianCanvas
├── myutil/
│   ├── AppletFrame.java    # Applet-to-Frame wrapper
│   ├── GL.java             # Graphics library utilities
│   └── SL.java             # String parsing utilities
├── Makefile                # Build configuration
└── .github/workflows/      # CI/CD configuration
```

## Algorithms

### Centroid
The arithmetic mean of all points:
- x_c = (1/n) Σ x_i
- y_c = (1/n) Σ y_i

### Component-wise Median
The median computed separately for each coordinate:
- x_m = median of all x-coordinates
- y_m = median of all y-coordinates

### Geometric Median (Weiszfeld Algorithm)
The point that minimizes the sum of distances to all other points:
- minimize Σ ||x - p_i||

The Weiszfeld algorithm iteratively updates:
- x_{k+1} = (Σ p_i/||x_k - p_i||) / (Σ 1/||x_k - p_i||)

This converges to the geometric median (also called the L1-median or Fermat point).

## Why Three Different "Centers"?

- **Centroid**: Minimizes sum of squared distances, sensitive to outliers
- **Component-wise Median**: Robust to outliers but not rotation-invariant
- **Geometric Median**: Robust to outliers AND rotation-invariant

The Cauchy distribution used for random points has heavy tails, often producing outliers that dramatically show the difference between these measures.

## Browser development

Preview the app locally using Docker or Python 3.13 with uv.

```sh
docker-compose up --build preview
uv sync --locked
uv run python scripts/build_site.py
uv run python -m http.server 8000 --bind 127.0.0.1 --directory build/site
```

Run the same Java parity, Chromium, lint, and type checks used in CI.

```sh
docker-compose run --build --rm -T js-check
docker-compose run --build --rm -T test
```
