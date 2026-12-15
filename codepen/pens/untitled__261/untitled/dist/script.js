async function loadData() {
  const res = await fetch('acho_navigator_backtest.csv');
  const text = await res.text();
  const rows = text.trim().split('\n').slice(1);
  const dates = [], hVals = [];
  for (let r of rows) {
    const [date,, ,h] = r.split(',');
    dates.push(date);
    hVals.push(parseFloat(h));
  }
  return {dates, hVals};
}

loadData().then(({dates, hVals}) => {
  const ctx = document.getElementById('chart').getContext('2d');
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: dates,
      datasets: [{
        label: 'Harmonic Index',
        data: hVals,
        borderColor: '#55f',
        borderWidth: 2,
        pointRadius: 0
      }]
    },
    options: {
      scales: {
        x: {display: false},
        y: {min: 0.3, max: 0.8}
      },
      plugins: {
        legend: {display: false}
      }
    }
  });

  const avg = hVals.reduce((a,b)=>a+b,0)/hVals.length;
  document.getElementById('info').textContent =
    `Average harmonic level: ${avg.toFixed(3)}`;
});