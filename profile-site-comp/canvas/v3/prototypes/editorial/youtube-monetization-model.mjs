export const targetHours = 8000;
export const watchVariationPercent = 20;

// Count whole calendar days in Japanese time. The first day accrues one day's watch time.
const msPerDay = 86400000;
const ruleStart = Date.UTC(2027,1,1);
function japanToday() {
  const parts = new Intl.DateTimeFormat('en-US',{year:'numeric',month:'numeric',day:'numeric',timeZone:'Asia/Tokyo'}).formatToParts(new Date());
  const date = Object.fromEntries(parts.map(p => [p.type, p.value]));
  return Date.UTC(Number(date.year),Number(date.month)-1,Number(date.day));
}
export function requiredViewsPerVideo(posts, watch) {
  const yearlyPosts = posts * 365 / 7;
  return Math.max(1, Math.ceil(Number((targetHours * 60 / (yearlyPosts * watch)).toPrecision(14))));
}

function scenario(label, style, watch, posts, views, start) {
  const yearlyPosts = posts * 365 / 7;
  const hours = Number((yearlyPosts * views * watch / 60).toPrecision(14));
  const minViews = requiredViewsPerVideo(posts,watch);
  let month = null, beforeRuleStart = false;
  if (hours >= targetHours) {
    const days = Math.max(1, Math.ceil(Number((365 * targetHours / hours).toPrecision(14))));
    const reached = start + (days - 1) * msPerDay;
    beforeRuleStart = reached < ruleStart;
    month = new Date(Math.max(ruleStart, reached));
  }
  const day = month ? (month.getTime() - start) / msPerDay + 1 : null;
  return {label,style,hours,minViews,month,day,beforeRuleStart};
}

export function calculate({kind, posts, avd, length, start = japanToday()}) {
  if (kind === 'baseline') {
    const views = requiredViewsPerVideo(posts, avd);
    const annualViews = Math.ceil(Number((targetHours * 60 / avd).toPrecision(14)));
    return {posts, watch: avd, views, annualViews};
  }
  const views = requiredViewsPerVideo(posts,avd);
  const delta = watchVariationPercent / 100;
  const scenarios = [
    scenario('楽観的', 'high', Math.min(avd * (1 + delta),length ?? Infinity),posts,views,start),
    scenario('普通', 'base', avd,posts,views,start),
    scenario('悲観的', 'low', avd * (1 - delta),posts,views,start)
  ];
  return {avd, posts, length, views, start, scenarios};
}
