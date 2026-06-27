# src/config_loader.py
import yaml
from pathlib import Path

def load_config():
    # Find the root directory of your project
    root_dir = Path(__file__).resolve().parent.parent
    config_path = root_dir / "config" / "config.yaml"
    
    # Read the YAML file
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
    return config

# Run this only if we execute this file directly
if __name__ == "__main__":
    config = load_config()
    print("Successfully loaded config!")
    print(f"Project Name: {config['system']['project_name']}")
    print(f"Chunk Size: {config['ingestion']['chunk_size']}")