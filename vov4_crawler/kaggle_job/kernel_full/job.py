import glob, os, runpy
os.environ["MAX_HOURS"] = "10.0"
runpy.run_path(glob.glob("/kaggle/input/**/run_job.py", recursive=True)[0], run_name="__main__")
