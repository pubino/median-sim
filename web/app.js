import { draw } from "./view.js";

/**
 * @template {Element} T
 * @param {string} id
 * @param {{new(): T}} constructor
 */
function find(id, constructor) {
  const node = document.getElementById(id);
  if (!(node instanceof constructor)) throw new Error(`Missing element ${id}`);
  return node;
}

const form = find("settings", HTMLFormElement);
const inputs = find("inputs", HTMLFieldSetElement);
const seed = find("seed", HTMLInputElement);
const compute = find("compute", HTMLButtonElement);
const newSeed = find("new-seed", HTMLButtonElement);
const play = find("play", HTMLButtonElement);
const iteration = find("iteration", HTMLInputElement);
const status = find("status", HTMLElement);
const error = find("error", HTMLElement);
const loading = find("loading", HTMLElement);
const retry = find("retry", HTMLButtonElement);
const canvas = find("plot", HTMLCanvasElement);
const output = find("iteration-value", HTMLElement);
const worker = new Worker(new URL("./worker.js", import.meta.url));
let generation = 0;
let timer = 0;
/** @type {import("./protocol").Result | undefined} */
let result;

function stop() {
  window.clearInterval(timer);
  timer = 0;
  play.textContent = "Play iterations";
}

function render() {
  if (!result) return;
  const step = iteration.valueAsNumber;
  output.textContent = `${step} of ${iteration.max}`;
  draw(canvas, result, step);
  const [, centroid, coordinateMedian, path] = result;
  for (const [id, estimate] of /** @type {[string, import("./protocol").Estimate][]} */ ([
    ["centroid", centroid], ["coordinate", coordinateMedian], ["weiszfeld", path[step]],
  ])) {
    find(id, HTMLElement).textContent = estimate[1].toFixed(4);
  }
}

function calculate() {
  stop();
  error.hidden = true;
  if (!form.reportValidity()) return;
  status.textContent = "Calculating…";
  compute.disabled = true;
  newSeed.disabled = true;
  iteration.disabled = true;
  play.disabled = true;
  /** @type {import("./protocol").Request} */
  const request = {
    id: ++generation,
    parameters: Array.from(inputs.querySelectorAll("input"), input => input.valueAsNumber),
  };
  worker.postMessage(request);
}

function showFatal() {
  worker.terminate();
  stop();
  inputs.disabled = compute.disabled = newSeed.disabled = true;
  play.disabled = iteration.disabled = true;
  status.textContent = "";
  loading.textContent = "Calculation unavailable";
  error.textContent = "Python could not load. Reload to try again.";
  error.hidden = false;
  retry.hidden = false;
}

worker.onerror = showFatal;
worker.onmessage = (/** @type {MessageEvent<import("./protocol").Reply>} */ { data }) => {
  if (data.type === "ready") {
    inputs.disabled = false;
    calculate();
    return;
  }
  if (data.type === "fatal") {
    showFatal();
    return;
  }
  if (!("id" in data) || data.id !== generation) return;
  compute.disabled = newSeed.disabled = false;
  loading.hidden = true;
  if (data.type === "error") {
    status.textContent = "";
    error.textContent = data.message;
    error.hidden = false;
    return;
  }
  result = data.result;
  iteration.value = "0";
  play.disabled = iteration.disabled = false;
  status.textContent = "Sample ready.";
  render();
};

form.addEventListener("submit", (event) => {
  event.preventDefault();
  calculate();
});
newSeed.addEventListener("click", () => {
  seed.value = String(crypto.getRandomValues(new Uint32Array(1))[0]);
  calculate();
});
iteration.addEventListener("input", () => {
  stop();
  render();
});
play.addEventListener("click", () => {
  if (timer) {
    stop();
    return;
  }
  if (iteration.value === iteration.max) {
    iteration.value = "0";
    render();
  }
  play.textContent = "Pause iterations";
  timer = window.setInterval(() => {
    iteration.stepUp();
    render();
    if (iteration.value === iteration.max) stop();
  }, 230);
});
new ResizeObserver(render).observe(canvas);
retry.addEventListener("click", () => window.location.reload());
