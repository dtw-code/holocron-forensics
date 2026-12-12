import profile from "../../../fixtures/profile.json";
import mistakes from "../../../fixtures/mistakes.json";
import recurring from "../../../fixtures/recurring.json";
import contests from "../../../fixtures/contests.json";
import difficulty from "../../../fixtures/difficulty.json";
import timepressure from "../../../fixtures/timepressure.json";
import longitudinal from "../../../fixtures/longitudinal.json";
import report from "../../../fixtures/report.json";
export const fixtures = {
  profile,
  mistakes,
  recurring,
  contests,
  difficulty,
  timepressure,
  longitudinal,
  report,
};
export const MISTAKE_LABELS = new Map(
  mistakes.mistakes.map((m) => [m.tag, m.label]),
);
