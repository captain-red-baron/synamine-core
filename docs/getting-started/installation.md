# Installation

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

## Install with pip

```bash
pip install synamine
```

### Optional dependencies

```bash
# Visualization (Graphviz + Matplotlib)
pip install "synamine[viz]"

# Machine learning
pip install "synamine[ml]"

# LLM integration
pip install "synamine[llm]"

# Everything
pip install "synamine[all]"
```

## Install with uv (from source)

```bash
git clone https://github.com/captain-red-baron/synamine-core.git
cd synamine-core
uv sync
```

### Optional dependencies with uv

```bash
uv sync --extra viz    # visualization
uv sync --extra ml     # machine learning
uv sync --extra all    # everything
```

## System dependencies

!!! note "Graphviz binary"
    For DFG, Petri Net, and Process Tree visualization, you need the
    [Graphviz](https://graphviz.org/download/) system binary installed:

    === "macOS"
        ```bash
        brew install graphviz
        ```

    === "Ubuntu/Debian"
        ```bash
        sudo apt install graphviz
        ```

    === "Windows"
        Download the installer from [graphviz.org](https://graphviz.org/download/).

## Development setup

```bash
git clone https://github.com/captain-red-baron/synamine-core.git
cd synamine-core
uv sync --extra viz       # install all deps including viz
uv run pre-commit install # set up pre-commit hooks
```
