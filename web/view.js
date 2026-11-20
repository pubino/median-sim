/**
 * @param {HTMLCanvasElement} canvas
 * @param {import("./protocol").Result} result
 * @param {number} iteration
 */
export function draw(canvas, [points, center, coordinateMedian, path], iteration) {
  const context = canvas.getContext("2d");
  const width = canvas.getBoundingClientRect().width;
  if (!context || !width) return;
  const pixels = Math.round(width * devicePixelRatio);
  if (canvas.width !== pixels || canvas.height !== pixels) {
    canvas.width = pixels;
    canvas.height = pixels;
  }
  const resolution = pixels / width;
  context.setTransform(resolution, 0, 0, resolution, 0, 0);
  const half = width / 2;
  const scale = (width - 26) / 1.02;
  const [wx, wy] = path[iteration][0];
  context.fillStyle = "#fff";
  context.fillRect(0, 0, width, width);

  context.strokeStyle = "#dce5ed";
  context.lineWidth = 1;
  context.beginPath();
  for (const [x, y] of points) {
    context.moveTo(half + x * scale, half - y * scale);
    context.lineTo(half + wx * scale, half - wy * scale);
  }
  context.stroke();

  context.strokeStyle = "#16846a";
  context.lineWidth = 1.5;
  context.beginPath();
  for (const [[x, y]] of path.slice(0, iteration + 1)) {
    context.lineTo(half + x * scale, half - y * scale);
  }
  context.stroke();

  context.fillStyle = "#8a344d";
  for (const [x, y] of points) {
    context.beginPath();
    context.arc(half + x * scale, half - y * scale, 3, 0, 2 * Math.PI);
    context.fill();
  }

  const [cx, cy] = center[0];
  const [mx, my] = coordinateMedian[0];
  context.strokeStyle = "#8e5700";
  context.beginPath();
  context.arc(half + mx * scale, half - my * scale, 7.5, 0, 2 * Math.PI);
  context.stroke();
  context.strokeStyle = "#2464a6";
  context.strokeRect(half + cx * scale - 5, half - cy * scale - 5, 10, 10);
  context.fillStyle = "#16846a";
  context.beginPath();
  context.arc(half + wx * scale, half - wy * scale, 4.5, 0, 2 * Math.PI);
  context.fill();
}
