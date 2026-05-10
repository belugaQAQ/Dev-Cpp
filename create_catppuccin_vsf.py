#!/usr/bin/env python3
"""
Catppuccin VSF Theme Generator for Dev-C++
This script analyzes VSF file structure and creates Catppuccin-themed VSF files
"""

import struct
import zlib
import os
from dataclasses import dataclass
from typing import List, Tuple, Dict, Any

# Catppuccin color palettes
CATPPUCCIN_PALETTES = {
    "Latte": {
        "base": "#EFF1F5", "text": "#4C4F69", "subtext1": "#5C5F77", "subtext0": "#6C6F85",
        "overlay2": "#7C7F93", "overlay1": "#8C8FA1", "overlay0": "#9CA0B0", "comment": "#9CA0B0",
        "rosewater": "#DC8A78", "flamingo": "#DD7878", "pink": "#EA76CB", "mauve": "#8839EF",
        "red": "#D20F39", "maroon": "#E64553", "peach": "#FE640B", "yellow": "#DF8E1D",
        "green": "#40A02B", "teal": "#179299", "sky": "#04A5E5", "sapphire": "#209FB5",
        "blue": "#1E66F5", "lavender": "#7287FD",
        "surface0": "#E6E9EF", "surface1": "#DCE0E8", "surface2": "#D0D5DD",
        "mantle": "#E6E9EF", "crust": "#DCE0E8"
    },
    "Frappé": {
        "base": "#303446", "text": "#C6D0F5", "subtext1": "#B5BFE2", "subtext0": "#A5ADCE",
        "overlay2": "#949CBB", "overlay1": "#838BA7", "overlay0": "#737994", "comment": "#737994",
        "rosewater": "#F2D5CF", "flamingo": "#EEBEBE", "pink": "#F4B8E4", "mauve": "#CA9EE6",
        "red": "#E78284", "maroon": "#EA999C", "peach": "#EF9F76", "yellow": "#E5C890",
        "green": "#A6D189", "teal": "#81C8BE", "sky": "#99D1DB", "sapphire": "#85C1DC",
        "blue": "#8CAAEE", "lavender": "#BABB F1",
        "surface0": "#414559", "surface1": "#51576D", "surface2": "#626880",
        "mantle": "#292C3C", "crust": "#232634"
    },
    "Macchiato": {
        "base": "#24273A", "text": "#CAD3F5", "subtext1": "#B8C0E0", "subtext0": "#A5ADCB",
        "overlay2": "#939AB7", "overlay1": "#8087A2", "overlay0": "#6E738D", "comment": "#6E738D",
        "rosewater": "#F4DBD6", "flamingo": "#F0C6C6", "pink": "#F5BDE6", "mauve": "#C6A0F6",
        "red": "#ED8796", "maroon": "#EE99A0", "peach": "#F5A97F", "yellow": "#EED49F",
        "green": "#A6DA95", "teal": "#8BD5CA", "sky": "#91D7E3", "sapphire": "#7DC4E4",
        "blue": "#8AADF4", "lavender": "#B7BDF8",
        "surface0": "#363A4F", "surface1": "#494D64", "surface2": "#5B6078",
        "mantle": "#1E2030", "crust": "#181926"
    },
    "Mocha": {
        "base": "#1E1E2E", "text": "#CDD6F4", "subtext1": "#BAC2DE", "subtext0": "#A6ADC8",
        "overlay2": "#9399B2", "overlay1": "#7F849C", "overlay0": "#6C7086", "comment": "#6C7086",
        "rosewater": "#F5E0DC", "flamingo": "#F2CDCD", "pink": "#F5C2E7", "mauve": "#CBA6F7",
        "red": "#F38BA8", "maroon": "#EBA0AC", "peach": "#FAB387", "yellow": "#F9E2AF",
        "green": "#A6E3A1", "teal": "#94E2D5", "sky": "#89DCEB", "sapphire": "#74C7EC",
        "blue": "#89B4FA", "lavender": "#B4BEFE",
        "surface0": "#313244", "surface1": "#45475A", "surface2": "#585B70",
        "mantle": "#181825", "crust": "#11111B"
    }
}

def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hex color to RGB tuple"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """Convert RGB tuple to hex color"""
    return '#{:02X}{:02X}{:02X}'.format(*rgb)

@dataclass
class VSFHeader:
    signature: str  # "VCL_STYLE 2.0"
    compressed_size: int
    uncompressed_size: int

class VSFAnalyzer:
    def __init__(self, vsf_path: str):
        self.vsf_path = vsf_path
        self.data = None
        self.header = None
        self.colors = {}
        self.bitmaps = []
        
    def load(self):
        with open(self.vsf_path, 'rb') as f:
            self.data = f.read()
        return self._parse_header()
    
    def _parse_header(self) -> bool:
        if len(self.data) < 20:
            return False
        
        sig_end = self.data.find(b'\x00')
        if sig_end == -1:
            return False
            
        signature = self.data[:sig_end].decode('ascii', errors='ignore')
        print(f"Signature: {signature}")
        
        if not signature.startswith("VCL_STYLE"):
            return False
            
        self.header = VSFHeader(
            signature=signature,
            compressed_size=len(self.data),
            uncompressed_size=0
        )
        return True
    
    def extract_colors(self) -> Dict[str, str]:
        colors_found = {}
        for i in range(0, len(self.data) - 3, 4):
            b = self.data[i:i+4]
            if len(b) == 4:
                r, g, b_val, a = struct.unpack('BBBB', b)
                if a >= 200 and r != g != b:
                    hex_color = rgb_to_hex((r, g, b_val))
                    if hex_color not in colors_found:
                        colors_found[hex_color] = 0
                    colors_found[hex_color] += 1
        
        self.colors = dict(sorted(colors_found.items(), key=lambda x: x[1], reverse=True)[:50])
        return self.colors
    
    def save_modified(self, output_path: str, color_replacements: Dict[str, str]):
        modified_data = bytearray(self.data)
        
        for old_hex, new_hex in color_replacements.items():
            old_rgb = hex_to_rgb(old_hex)
            new_rgb = hex_to_rgb(new_hex)
            
            old_bytes = bytes([old_rgb[2], old_rgb[1], old_rgb[0], 255])
            new_bytes = bytes([new_rgb[2], new_rgb[1], new_rgb[0], 255])
            
            pos = 0
            while True:
                pos = modified_data.find(old_bytes, pos)
                if pos == -1:
                    break
                modified_data[pos:pos+4] = new_bytes
                pos += 4
        
        with open(output_path, 'wb') as f:
            f.write(modified_data)
        
        print(f"Saved modified VSF to: {output_path}")

def create_catppuccin_theme(base_vsf: str, palette_name: str, output_dir: str):
    analyzer = VSFAnalyzer(base_vsf)
    if not analyzer.load():
        print("Failed to load VSF file")
        return None
    
    colors = analyzer.extract_colors()
    print(f"\nFound {len(colors)} unique colors in base theme")
    print("Top 10 colors:")
    for i, (color, count) in enumerate(list(colors.items())[:10]):
        print(f"  {i+1}. {color} (count: {count})")
    
    palette = CATPPUCCIN_PALETTES.get(palette_name)
    if not palette:
        print(f"Palette '{palette_name}' not found")
        return None
    
    output_path = os.path.join(output_dir, f"Catppuccin_{palette_name}.vsf")
    
    color_map = {
        "#000000": palette["crust"],
        "#1A1A1A": palette["mantle"],
        "#2D2D2D": palette["base"],
        "#3D3D3D": palette["surface0"],
        "#4A4A4A": palette["surface1"],
        "#5A5A5A": palette["surface2"],
        "#6A6A6A": palette["overlay0"],
        "#7A7A7A": palette["overlay1"],
        "#8A8A8A": palette["overlay2"],
        "#9A9A9A": palette["subtext0"],
        "#AAAAAA": palette["subtext1"],
        "#CCCCCC": palette["text"],
        "#FFFFFF": palette["base"],
        "#007ACC": palette["blue"],
        "#0066B8": palette["sapphire"],
        "#FF0000": palette["red"],
        "#00FF00": palette["green"],
        "#FFFF00": palette["yellow"],
        "#FF00FF": palette["pink"],
        "#00FFFF": palette["sky"],
    }
    
    filtered_map = {k: v for k, v in color_map.items() if k in colors}
    
    if not filtered_map:
        print("No matching colors to replace, using smart replacement...")
        sorted_colors = list(colors.keys())[:5]
        if palette_name == "Latte":
            target_colors = [palette["base"], palette["surface2"], palette["surface1"], 
                           palette["overlay1"], palette["text"]]
        else:
            target_colors = [palette["crust"], palette["mantle"], palette["base"], 
                           palette["surface1"], palette["text"]]
        
        filtered_map = {sorted_colors[i]: target_colors[i] for i in range(min(len(sorted_colors), len(target_colors)))}
    
    print(f"\nApplying {len(filtered_map)} color replacements for {palette_name}...")
    for old, new in filtered_map.items():
        print(f"  {old} -> {new}")
    
    analyzer.save_modified(output_path, filtered_map)
    return output_path

if __name__ == "__main__":
    base_vsf = "/workspace/Source/VCL/vcl-styles-utils/Demos/Styles_HighDPI/CyanNight.vsf"
    output_dir = "/workspace/Catppuccin"
    
    os.makedirs(output_dir, exist_ok=True)
    
    print("=" * 60)
    print("Catppuccin VSF Theme Generator")
    print("=" * 60)
    
    for palette in ["Mocha", "Macchiato", "Frappé", "Latte"]:
        print(f"\n{'='*60}")
        print(f"Creating Catppuccin {palette} theme...")
        print("=" * 60)
        result = create_catppuccin_theme(base_vsf, palette, output_dir)
        if result:
            print(f"✓ Created: {result}")
    
    print("\n" + "=" * 60)
    print("Done! Copy the .vsf files to Dev-C++\\Themes folder")
    print("=" * 60)
