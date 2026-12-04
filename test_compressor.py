import os
import json
import shutil
from ast_compressor import compress_codebase

def generate_mock_project(root_dir):
    print(f"Generating mock project folder structure in {root_dir}...")
    os.makedirs(root_dir, exist_ok=True)
    
    # 1. Mock Python file
    py_content = """import os
from datetime import datetime

class DatabaseConnection(object):
    def __init__(self, host, port):
        self.host = host
        self.port = port
        
    def query(self, sql: str) -> list:
        print("Executing SQL: " + sql)
        return []

def main_runner():
    db = DatabaseConnection("localhost", 5432)
    db.query("SELECT * FROM users")
"""
    with open(os.path.join(root_dir, "db.py"), "w", encoding="utf-8") as f:
        f.write(py_content)
        
    # 2. Mock JS/TS file
    js_content = """import { Component } from 'react';

class UserProfile extends Component {
  constructor(props) {
    super(props);
  }
  
  renderProfile = (userId) => {
    console.log("Loading user ID: " + userId);
  }
}

export function formatUserDisplayName(firstName, lastName) {
  return firstName + " " + lastName;
}
"""
    with open(os.path.join(root_dir, "profile.js"), "w", encoding="utf-8") as f:
        f.write(js_content)
        
    # 3. Mock Rust file
    rs_content = """use std::process::Command;
pub mod parser;

pub struct SystemSpecs {
    pub ram: f64,
    pub cores: usize
}

pub fn get_specs(verbose: bool) -> SystemSpecs {
    if verbose {
        println!("Checking specs...");
    }
    SystemSpecs { ram: 16.0, cores: 8 }
}
"""
    with open(os.path.join(root_dir, "specs.rs"), "w", encoding="utf-8") as f:
        f.write(rs_content)

def cleanup_mock_project(root_dir):
    print(f"\nCleaning up mock project directory: {root_dir}...")
    if os.path.exists(root_dir):
        try:
            shutil.rmtree(root_dir)
            print("Removed successfully.")
        except Exception as e:
            print(f"Error removing directory: {e}")

def run_tests():
    print("==================================================")
    print("RUNNING ZERO-TOKEN-AST-COMPRESSOR UNIT TESTS")
    print("==================================================")
    
    mock_root = "mock_project_dir"
    try:
        generate_mock_project(mock_root)
        
        # Run compression engine
        print("\nCompressing mock project...")
        summary = compress_codebase(mock_root)
        print("Generated Summary:\n" + "="*30 + "\n" + summary + "\n" + "="*30)
        
        # Verify content presence
        # Check Python extractions
        assert "db.py" in summary, "Python file not parsed"
        assert "[class] DatabaseConnection" in summary, "Python class not extracted"
        assert "[fn] query(self, sql: str) -> list" in summary, "Python method not extracted"
        assert "[fn] main_runner()" in summary, "Python function not extracted"
        
        # Check JS extractions
        assert "profile.js" in summary, "JS file not parsed"
        assert "[class] UserProfile" in summary, "JS class not extracted"
        assert "[fn] renderProfile(userId)" in summary, "JS arrow function not extracted"
        assert "[fn] formatUserDisplayName(firstName, lastName)" in summary, "JS function not extracted"
        
        # Check Rust extractions
        assert "specs.rs" in summary, "Rust file not parsed"
        assert "[struct] SystemSpecs" in summary, "Rust struct not extracted"
        assert "[fn] get_specs(verbose: bool) -> SystemSpecs" in summary, "Rust function not extracted"
        assert "[mod] pub mod parser;" in summary, "Rust mod not extracted"
        
        print("\n==================================================")
        print("ALL COMPRESSOR UNIT TESTS PASSED!")
        print("==================================================")
        
    except Exception as e:
        print(f"\nUnit tests failed: {e}")
        raise e
    finally:
        cleanup_mock_project(mock_root)

if __name__ == "__main__":
    run_tests()
