import test from 'node:test';
import assert from 'node:assert/strict';
import { calculate, requiredViewsPerVideo, targetHours } from './prototypes/editorial/youtube-monetization-model.mjs';

test('365-day targets round up to a whole view', () => {
  assert.deepEqual(calculate({kind: 'baseline', posts: 5, avd: 3}),
    {posts: 5, watch: 3, views: 614, annualViews: 160000});
  assert.equal(requiredViewsPerVideo(6, 3), 512);
  assert.equal(requiredViewsPerVideo(0.5, 3.5), 5261);
});

test('forecast keeps the same view count and varies watch duration by 20%', () => {
  const report = calculate({posts: 5, avd: 3, start: Date.UTC(2026, 11, 11)});
  assert.equal(report.views, 614);
  assert.deepEqual(report.scenarios.map(({hours}) => Math.floor(hours)), [9604, 8003, 6403]);
  assert.deepEqual(report.scenarios.map(({minViews}) => minViews), [512, 614, 768]);
  assert.deepEqual(report.scenarios.map(({day}) => day), [305, 365, null]);
  assert.equal(report.scenarios.at(-1).minViews - report.views, 154);
});

test('video length caps the optimistic viewing time', () => {
  const report = calculate({posts: 5, avd: 3, length: 3, start: Date.UTC(2026, 11, 11)});
  assert.equal(report.scenarios[0].hours, report.scenarios[1].hours);
  assert.equal(report.scenarios[0].minViews, report.scenarios[1].minViews);
});

test('an exact target is achieved and application dates respect the rule start', () => {
  const exact = calculate({posts: 7, avd: 480000 / 365, start: Date.UTC(2027, 1, 1)});
  assert.equal(exact.views, 1);
  assert.equal(exact.scenarios[1].hours, targetHours);
  assert.equal(exact.scenarios[1].day, 365);

  const early = calculate({posts: 5, avd: 3, start: Date.UTC(2026, 0, 1)});
  assert.equal(early.scenarios[0].beforeRuleStart, true);
  assert.equal(early.scenarios[0].month.toISOString().slice(0, 10), '2027-02-01');
});
