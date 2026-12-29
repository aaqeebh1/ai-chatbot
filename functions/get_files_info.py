import os

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}




def get_files_info(working_directory:str, directory:str = ".")-> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)

        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        
        file_details:list[str] = []
        for item in os.listdir(target_dir):
            name = os.path.join(target_dir, item)
            size = os.path.getsize(name)
            is_dir = os.path.isdir(name)
            result = f"- {item}: file_size={size}, is_dir={is_dir}"
            file_details.append(result)
        joined_files = ('\n').join(file_details)

        return joined_files



    except Exception as e:  # noqa: BLE001
        return  f"Error: {e}"



