import os
import sys
import runpy


def main():


    if getattr(sys, "frozen", False):
        # Running as SonicROM.exe
        app_dir = os.path.dirname(os.path.abspath(sys.executable))
    else:
        # Running Launcher.py normally
        app_dir = os.path.dirname(os.path.abspath(__file__))

    build_dir = os.path.join(
        app_dir,
        "build_0.4.0"
    )

    main_file = os.path.join(
        build_dir,
        "Main.py"
    )

    # Allow Main.py to import compression.py and settings.py
    sys.path.insert(0, build_dir)

    if not os.path.exists(main_file):
        print("ERROR: SonicROM build files not found. Try re-downloading the software")
        print(main_file)
        return

    # Run Main.py as the main program
    try:
        runpy.run_path(
            main_file,
            run_name="__main__"
        )

    except Exception as e:
            import traceback
            traceback.print_exc()

            import tkinter.messagebox as messagebox

            messagebox.showerror(
            "SonicROM Error",
            f"An error occurred:\n\n{e}"
            )


if __name__ == "__main__":
    main()