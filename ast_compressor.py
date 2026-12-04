import os
import sys
import re
from datetime import datetime

IGNORE_DIRS = {".git", "node_modules", "dist", "target", "build", "__pycache__", ".tauri", "target-tauri", ".venv", "venv", "env"}
IGNORE_FILES = {".gitignore", "package-lock.json", "Cargo.lock", "LICENSE"}

CPP_CONTROL_KEYWORDS = {"if", "else", "for", "while", "switch", "catch", "return", "sizeof", "alignof"}

# Regex mappings for different language structures
LANG_PATTERNS = {
    "py": {
        "class": re.compile(r"^\s*class\s+([a-zA-Z0-9_]+)(?:\s*\((.*?)\))?\s*:"),
        "function": re.compile(r"^\s*(?:async\s+)?def\s+([a-zA-Z0-9_]+)\s*\((.*?)\)(?:\s*->\s*(.*?))?\s*:"),
        "import": re.compile(r"^\s*(?:import\s+[a-zA-Z0-9_,\*\s]+|from\s+[a-zA-Z0-9_\.\s]+\s+import\s+[a-zA-Z0-9_,\*\s]+)")
    },
    "js": {
        "class": re.compile(r"^\s*(?:export\s+)?class\s+([a-zA-Z0-9_]+)"),
        "function": re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([a-zA-Z0-9_]+)\s*\((.*?)\)"),
        "arrow_fn": re.compile(r"^\s*(?:export\s+)?(?:const|let|var)?\s*([a-zA-Z0-9_]+)\s*=\s*(?:async\s+)?\((.*?)\)\s*=>"),
        "import": re.compile(r"^\s*(?:import\s+.+from\s+['\"].+['\"]|const\s+.+=\s*require\(.+?\))")
    },
    "ts": {
        "class": re.compile(r"^\s*(?:export\s+)?class\s+([a-zA-Z0-9_]+)"),
        "function": re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([a-zA-Z0-9_]+)\s*\((.*?)\)"),
        "arrow_fn": re.compile(r"^\s*(?:export\s+)?(?:const|let|var)?\s*([a-zA-Z0-9_]+)\s*=\s*(?:async\s+)?\((.*?)\)\s*=>"),
        "interface": re.compile(r"^\s*(?:export\s+)?(?:interface|type)\s+([a-zA-Z0-9_]+)"),
        "import": re.compile(r"^\s*(?:import\s+.+from\s+['\"].+['\"]|const\s+.+=\s*require\(.+?\))")
    },
    "tsx": {
        "class": re.compile(r"^\s*(?:export\s+)?class\s+([a-zA-Z0-9_]+)"),
        "function": re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([a-zA-Z0-9_]+)\s*\((.*?)\)"),
        "arrow_fn": re.compile(r"^\s*(?:export\s+)?(?:const|let|var)?\s*([a-zA-Z0-9_]+)\s*=\s*(?:async\s+)?\((.*?)\)\s*=>"),
        "interface": re.compile(r"^\s*(?:export\s+)?(?:interface|type)\s+([a-zA-Z0-9_]+)"),
        "import": re.compile(r"^\s*(?:import\s+.+from\s+['\"].+['\"]|const\s+.+=\s*require\(.+?\))")
    },
    "rs": {
        "struct_enum": re.compile(r"^\s*(?:pub\s+)?(?:struct|enum|union)\s+([a-zA-Z0-9_<>]+)"),
        "function": re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+([a-zA-Z0-9_]+)\s*(?:<.*?>)?\s*\((.*?)\)(?:\s*->\s*([^{]+))?"),
        "trait": re.compile(r"^\s*(?:pub\s+)?trait\s+([a-zA-Z0-9_]+)"),
        "import": re.compile(r"^\s*(?:pub\s+)?use\s+([a-zA-Z0-9_::\{\},\*\s]+);"),
        "mod": re.compile(r"^\s*(?:pub\s+)?mod\s+([a-zA-Z0-9_]+);")
    },
    "go": {
        "function": re.compile(r"^\s*func\s+(?:\(.*?\)\s+)?([a-zA-Z0-9_]+)\s*\((.*?)\)"),
        "struct_interface": re.compile(r"^\s*type\s+([a-zA-Z0-9_]+)\s+(struct|interface)"),
        "import": re.compile(r"^\s*import\s+(?:\"|(?:\(.*?\)))")
    },
    "cpp": {
        "class": re.compile(r"^\s*(?:class|struct)\s+([a-zA-Z0-9_]+)"),
        "function": re.compile(r"^\s*(?:(?:static|inline|virtual|constexpr|extern|const)\s+){0,3}[a-zA-Z_][a-zA-Z0-9_:<>*&]*\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^()]*)\)(?:\s*const)?\s*(?:\{|;)?\s*$"),
        "import": re.compile(r"^\s*#include\s+([<\"].+?[>\"])")
    }
}
# Add alias for header files
LANG_PATTERNS["h"] = LANG_PATTERNS["cpp"]
LANG_PATTERNS["hpp"] = LANG_PATTERNS["cpp"]

TYPE_TAGS = {
    "class": "class",
    "struct_enum": "struct",
    "interface": "interface",
    "struct_interface": "struct",
    "trait": "trait",
}

def clean_signature(sig):
    # Remove excessive spaces and clean formatting
    return re.sub(r'\s+', ' ', sig).strip()

def parse_code_file(filepath):
    ext = os.path.splitext(filepath)[1].lstrip('.').lower()
    if ext not in LANG_PATTERNS:
        return None
        
    patterns = LANG_PATTERNS[ext]
    lines_summary = []
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                stripped = line.strip()
                if not stripped or stripped.startswith("//") or stripped.startswith("/*"):
                    continue
                # Allow C/C++ #include before skipping '#' comments
                if stripped.startswith("#"):
                    if ext in ("cpp", "h", "hpp") and "import" in patterns:
                        match = patterns["import"].match(line)
                        if match:
                            lines_summary.append(f"  [imp] {clean_signature(stripped)}")
                    continue
                    
                # Match imports
                if "import" in patterns:
                    match = patterns["import"].match(line)
                    if match:
                        lines_summary.append(f"  [imp] {clean_signature(stripped)}")
                        continue
                
                # Match mods (Rust specific)
                if ext == "rs" and "mod" in patterns:
                    match = patterns["mod"].match(line)
                    if match:
                        lines_summary.append(f"  [mod] {match.group(0).strip()}")
                        continue
                
                # Match classes / structs / interfaces / traits
                matched_type = False
                for type_key in ["class", "struct_enum", "interface", "struct_interface", "trait"]:
                    if type_key in patterns:
                        match = patterns[type_key].match(line)
                        if match:
                            tag = TYPE_TAGS.get(type_key, type_key)
                            lines_summary.append(f"  [{tag}] {match.group(1)}")
                            matched_type = True
                            break
                if matched_type:
                    continue
                            
                # Match functions
                for fn_key in ["function", "arrow_fn"]:
                    if fn_key in patterns:
                        match = patterns[fn_key].match(line)
                        if match:
                            name = match.group(1)
                            if ext in ("cpp", "h", "hpp") and name in CPP_CONTROL_KEYWORDS:
                                break
                            params = clean_signature(match.group(2))
                            if len(params) > 50:
                                params = params[:47] + "..."
                            ret = f" -> {match.group(3).strip()}" if len(match.groups()) >= 3 and match.group(3) else ""
                            lines_summary.append(f"  [fn] {name}({params}){ret}")
                            break
    except Exception as e:
        return [f"  [ERROR] Failed to parse file: {e}"]
        
    return lines_summary

def compress_codebase(root_path):
    output_lines = []
    output_lines.append("=== CODEBASE SUMMARIZED FOR LLM ===")
    output_lines.append(f"Directory Root: {os.path.basename(os.path.abspath(root_path))}")
    output_lines.append(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    output_lines.append("=" * 40 + "\n")
    
    total_files = 0
    parsed_files = 0
    
    for root, dirs, files in os.walk(root_path):
        # Skip ignored folders in-place
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        
        for file in files:
            if file in IGNORE_FILES:
                continue
                
            total_files += 1
            file_path = os.path.join(root, file)
            if os.path.islink(file_path):
                continue
            rel_path = os.path.relpath(file_path, root_path)
            
            # Run language structural parser
            summary = parse_code_file(file_path)
            if summary is not None:
                parsed_files += 1
                output_lines.append(f"--- File: {rel_path.replace(os.sep, '/')} ---")
                if summary:
                    output_lines.extend(summary)
                else:
                    output_lines.append("  (empty or no API signatures found)")
                output_lines.append("")
                
    output_lines.append("=== Summary ===")
    output_lines.append(f"Total files found: {total_files}")
    output_lines.append(f"Files structurally parsed: {parsed_files}")
    
    return "\n".join(output_lines)

def main():
    if len(sys.argv) < 2:
        print("Usage: python ast_compressor.py <codebase_directory_path> [output_summary_file]")
        sys.exit(1)
        
    root_dir = sys.argv[1]
    if not os.path.exists(root_dir) or not os.path.isdir(root_dir):
        print(f"Error: Target directory does not exist or is not a folder: {root_dir}")
        sys.exit(1)
        
    print(f"Scanning codebase: {root_dir}...")
    dense_summary = compress_codebase(root_dir)
    
    if len(sys.argv) >= 3:
        out_path = sys.argv[2]
    else:
        out_path = "codebase_summary.txt"
        
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(dense_summary)
        print(f"SUCCESS: Codebase summary saved to {out_path}")
        # Print size reductions
        orig_char_count = 0
        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
            for file in files:
                if file in IGNORE_FILES:
                    continue
                ext = os.path.splitext(file)[1].lstrip('.').lower()
                if ext in LANG_PATTERNS:
                    try:
                        orig_char_count += os.path.getsize(os.path.join(root, file))
                    except:
                        pass
        comp_size = len(dense_summary.encode('utf-8'))
        reduction = (1 - (comp_size / max(1, orig_char_count))) * 100
        print(f"Original codebase code size: {orig_char_count / 1024:.2f} KB")
        print(f"Compressed structural summary size: {comp_size / 1024:.2f} KB")
        print(f"Compression reduction: {reduction:.1f}% less data to send to LLM!")
    except Exception as e:
        print(f"Error saving summary file: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
