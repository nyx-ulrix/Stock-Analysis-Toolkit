// Runs the project's own Python files, unchanged, in the visitor's browser (Pyodide).
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

const SETUP = `
import os, runpy, subprocess, sys, types, warnings
from js import demo_png

os.environ.update(DEMO_ENV)
os.chdir(DEMO_CWD)
sys.stdout.reconfigure(line_buffering=True)
warnings.filterwarnings("ignore", message=".*non-interactive.*")

def run_file(path):
    folder = os.path.dirname(os.path.abspath(path))
    sys.path.insert(0, folder)
    try:
        runpy.run_path(path, run_name="__main__")
    except SystemExit:
        pass
    finally:
        sys.path.remove(folder)

def send_png(data):
    from pyodide.ffi import to_js
    demo_png(to_js(data))

# A browser has no processes: run the script here, then show the charts it saved.
def run(args, **_):
    run_file(args[-1])
    for folder, _dirs, names in os.walk("/app"):
        for name in names:
            if name.endswith(".png"):
                path = os.path.join(folder, name)
                with open(path, "rb") as f:
                    send_png(f.read())
                os.remove(path)
subprocess.run = run

# MPLBACKEND=module://demo_chart makes plt.show() send the chart to the page.
def show(*_a, **_k):
    import io
    from matplotlib import pyplot as plt
    for number in plt.get_fignums():
        png = io.BytesIO()
        plt.figure(number).savefig(png, format="png", dpi=100)
        send_png(png.getvalue())
    plt.close("all")

chart = types.ModuleType("demo_chart")
chart.show = show
sys.modules["demo_chart"] = chart
from matplotlib.backend_bases import FigureManagerBase
from matplotlib.backends.backend_agg import FigureCanvasAgg
chart.FigureCanvas, chart.FigureManager = FigureCanvasAgg, FigureManagerBase
warnings.filterwarnings("ignore", category=DeprecationWarning)
`;

onmessage = async ({ data: { DEMO, shared } }) => {
  const signal = new Int32Array(shared, 0, 2), bytes = new Uint8Array(shared, 8);
  const say = (text) => postMessage({ text });
  try {
    say("Loading Python into your browser. The first visit takes a little longer...\n");
    const py = await loadPyodide();
    await py.loadPackage(["matplotlib"], { messageCallback() {} });
    await Promise.all(DEMO.files.map(async (name) => {
      const res = await fetch(name);
      if (!res.ok) throw new Error(`${name}: ${res.status}`);
      py.FS.mkdirTree("/app/" + name.split("/").slice(0, -1).join("/"));
      py.FS.writeFile("/app/" + name, new Uint8Array(await res.arrayBuffer()));
    }));

    const utf8 = new TextDecoder();
    const write = (buf) => { say(utf8.decode(buf.slice(), { stream: true })); return buf.length; };
    py.setStdout({ write });
    py.setStderr({ write });
    py.setStdin({
      stdin() {
        postMessage({ input: true });
        Atomics.wait(signal, 0, 0);
        Atomics.store(signal, 0, 0);
        return new TextDecoder().decode(bytes.slice(0, signal[1]));
      },
    });
    self.demo_png = (png) => postMessage({ png });
    py.globals.set("DEMO_ENV", py.toPy(DEMO.env));
    py.globals.set("DEMO_CWD", "/app");
    py.runPython(SETUP);
    postMessage({ clear: true });
    py.runPython(`run_file("/app/${DEMO.entry}")`);
  } catch (e) {
    say("\n" + (e.message || e) + "\n");
  }
  postMessage({ end: true });
};
