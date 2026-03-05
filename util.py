import ctypes
import subprocess
import sys


def enable_ansi_colors() -> None:
    """Enable ANSI color codes in Windows CMD/PowerShell"""
    try:
        kernel32 = ctypes.windll.kernel32
        # Get handle to stdout
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE = -11
        # Get current console mode
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        # Enable VIRTUAL_TERMINAL_PROCESSING (0x0004)
        mode.value |= 0x0004
        kernel32.SetConsoleMode(handle, mode)
    except Exception:
        pass  # Silently fail if we can't enable colors


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> None:
    params = [f'"{arg}"' for arg in sys.argv if arg != "--elevated"]
    params.append("--elevated")
    param_str = " ".join(params)

    rc = ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        param_str,
        None,
        1,
    )
    if rc <= 32:
        raise RuntimeError(f"Elevation failed (ShellExecuteW={rc}).")


def run_manage_bde_protectors_get(drive: str = "C:") -> int:
    cmd = ["manage-bde", "-protectors", "-get", drive]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0 and result.stdout:
        # Parse the output to extract ID and Password from Numerical Password sections
        lines = result.stdout.split('\n')
        
        print("\n" + "="*50)
        print("Recovery Keys:")
        print("="*50)
        
        i = 0
        in_numerical_password_section = False
        current_id = None
        
        while i < len(lines):
            line = lines[i]
            
            # Check if we're entering a Numerical Password section
            if "Numerical Password:" in line:
                in_numerical_password_section = True
                current_id = None
            # Check if we're entering a different protector type section
            elif line.strip() and line.strip().endswith(":") and not line.strip().startswith("Password:"):
                # Reset if we enter a non-password section (like TPM:, External Key:, etc.)
                if ":" in line and not "ID:" in line:
                    in_numerical_password_section = False
                    current_id = None
            
            # Extract ID if we're in a numerical password section
            if in_numerical_password_section and "ID:" in line:
                current_id = line.split("ID:")[1].strip()
                print(f"\nID: {current_id}")
            
            # Extract password if we find "Password:" label
            if in_numerical_password_section and current_id and "Password:" in line and "ID:" not in line:
                # The actual password is on the next line
                if i + 1 < len(lines):
                    password = lines[i + 1].strip()
                    if password:
                        print(f"Password: {password}")
                        # Reset to look for next protector
                        current_id = None
            
            i += 1
        
        print("="*50 + "\n")
    elif result.stderr:
        print(result.stderr, end="", file=sys.stderr)

    return result.returncode


def turn_off_bl(drive: str = "C:") -> int:
    cmd = ["manage-bde", "-off", drive]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)

    return result.returncode


def suspend_bl(drive: str = "C:") -> int:
    cmd = ["manage-bde", "-protectors", "-disable", drive]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)

    return result.returncode


def get_bl_status(drive: str = "C:")  -> int:
    cmd = ["manage-bde", "-status", drive]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)

    return result.returncode


def show_menu() -> None:
    print("\n" + "="*50)
    print("Goated Unlocker - enjoy!")
    print("\033[41m\033[97mDELETE THIS FILE (FROM RECYCLE BIN AS WELL) IMMEDIATELY ONCE YOU ARE DONE\033[0m")
    print("="*50)
    print("1. Get Protectors (ID/Password)")
    print("2. Turn Off")
    print("3. Suspend ")
    print("4. Get Status")
    print("5. Exit")
    print("="*50)


def run_terminal(drive: str = "C:") -> None:
    while True:
        show_menu()
        choice = input("\nEnter command: ").strip()

        if choice == "getprotectorsplssavethem":
            print("\n")
            run_manage_bde_protectors_get(drive)
            input("\nPress Enter to return to menu...")
        elif choice == "turnoffresetsprotectors":
            print("\n")
            turn_off_bl(drive)
            input("\nPress Enter to return to menu...")
        elif choice == "suspenddoesnotresetprotectors":
            print("\n")
            suspend_bl(drive)
            input("\nPress Enter to return to menu...")
        elif choice == "getstatus":
            print("\n")
            get_bl_status(drive)
            input("\nPress Enter to return to menu...")
        elif choice == "5":
            print("\nExiting...")
            break
        else:
            print("\nInvalid choice. Please enter a valid command.")
            input("\nPress Enter to continue...")


def main() -> None:
    # Enable ANSI colors in Windows terminal
    enable_ansi_colors()
    
    art = r"""
g                 *************                      
g              ********+**+*******                   
g            *****+           +*****                 
g           *****    ++***++    +****                
g          ****    +*********+   +****               
g         ****   +****     ****   =****              
g         ***+   ****       ***+   +***    w *****    
g         ****  +***        ***+   **** w *******     
g         ****  ****         ***+  ****  w*****       
g         ****  ****         *********               
g         ****  ****            ****    w ****        
g         ****  ****                    w *******     
b      *********************************** w *****    
b     **************************************         
b    ****                              b +***         
b    ***+     c      +******++         b  +***         
b    ***+     c     +***^^^****        b  +***         
b    ***+     c    =**+     +***       b  +***         
b    ***+     c    +**+     +***       b  +***         
b    ***+     c     ***+   +***+       b  +***         
b    ***+     c      **** =**+          b +***         
b    ***+     c      **** =**+         b  +***         
b    ***+     c      **** =**+         b  +***         
b    ***+     c      ****++**+         b  +***         
b    ***+     c      ********+         b  +***         
b    ***+     c       ******+          b  +***         
b     ***+++++++++++++++++++++++++++++++****         
b     *************************************
"""

    colors = {
        "g": "\033[32m",  # green
        "b": "\033[34m",  # dark blue
        "c": "\033[96m",  # light blue
        "w": "\033[97m",  # white
    }

    reset = "\033[0m"
    current = ""

    for ch in art:
        if ch in colors:
            current = colors[ch]
            continue
        print(f"{current}{ch}{reset}", end="")

    drive = "C:"
    elevated_flag = "--elevated" in sys.argv

    if not is_admin():
        if elevated_flag:
            raise RuntimeError("Process is still not elevated after runas attempt.")
        print("You need to run this in the Python app/executor, not an IDE terminal!")
        relaunch_as_admin()
        return

    # Run the interactive terminal
    run_terminal(drive)


if __name__ == "__main__":
    main()