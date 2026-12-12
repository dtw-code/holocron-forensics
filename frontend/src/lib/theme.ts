export const colors = ["#61e4c3", "#8baeff", "#fac574", "#bc97fc", "#ff828c"];
export const ramp = ["#24505a", "#277375", "#329e92", "#46beaa", colors[0]];
export const axis = {
  stroke: "#96a9bf",
  fontSize: 12,
  tickLine: false,
  axisLine: false,
};
export const tip = {
  background: "#152334",
  border: "1px solid #405166",
  borderRadius: 7,
};
export const pct = (v: number) => Math.round(v * 100) + "%";
export const signed = (v: number) => (v > 0 ? "+" : "") + v.toFixed(0);
