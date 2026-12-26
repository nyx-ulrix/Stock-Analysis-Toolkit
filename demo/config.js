const DEMO = {
  title: "DSA Benchmarking Suite",
  about: "The real Python program, running in your browser. Timings are for your device; the largest inputs are left out.",
  entry: "CLIMainInterface.py",
  env: { MPLBACKEND: "agg", BENCH_MAX_N: "2000" },
  files: [
    "CLIMainInterface.py", "Question1/Question1.py", "Question2/Question2a.py", "Question2/Question2b.py",
    "Question3/Question3a.py", "Question3/Question3b.py", "Datasets/DatasetLoader.py",
    "Datasets/float1000.txt", "Datasets/float10000.txt", "Datasets/int1000.txt", "Datasets/int10000.txt",
  ],
};
