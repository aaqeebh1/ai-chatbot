import os
import subprocess

schema_run_python_file = {
    "type":  "function",
    "function": {
        "name": "run_python_file",
        "description": "Directly executes a specified Python file relative to the working directory with optional command-line arguments (no directory listing needed first). Returns stdout, stderr, and the exit code if non-zero.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "The path to the Python file to execute, relative to the working directory."
                },
                "args": {
                    "type": "array",
                    "description": "Optional list of string command-line arguments to pass to the Python script.",
                    "items": {"type": "string"}
                }
            },
            "required": ["file_path",]
        }
    }
}

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
                
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'                  

        
        command = ["python", target_file]
        if args: command.extend(args)

        result = subprocess.run(
            command,
            cwd=working_dir_abs,
            capture_output=True,
            text=True,
            timeout=30,
            check=False
        )

        
        output_string = []
        if  result.returncode != 0:
            output_string.append(f"Process exited with code {result.returncode}")
        if not result.stdout and not result.stderr:
            output_string.append("No output produced")
        if result.stdout:
            output_string.append(f"STDOUT: {result.stdout}")
        if result.stderr:
            output_string.append(f"STDERR: {result.stderr}")
        joined_output = ('\n').join(output_string)
        return joined_output
            
    except Exception as e:  # noqa: BLE001
        return f"Error: executing Python file: {e}"