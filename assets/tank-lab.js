const invalidLevel = document.querySelector('#invalid-level');
const missingFeedback = document.querySelector('#missing-feedback');
const status = document.querySelector('#tank-status');
const log = document.querySelector('#tank-log');
let tank;

function record() {
  const {time, level, state, inlet, feedback} = tank;
  const value = tank.invalid ? 'Invalid' : level + '%';
  status.textContent = 'Time ' + time + ' s · Level ' + value + ' · ' + state;
  const row = log.insertRow(0);
  for (const cell of [time + ' s', value, state, inlet ? 'On' : 'Off', feedback ? 'Open' : 'Closed']) {
    row.insertCell().textContent = cell;
  }
}

function reset() {
  tank = {time: 0, level: 20, state: 'Idle', inlet: false, feedback: false,
    start: false, invalid: false, wait: 0};
  invalidLevel.checked = false;
  missingFeedback.checked = false;
  log.replaceChildren();
  record();
}

function step() {
  tank.time += 1;
  tank.invalid = invalidLevel.checked;
  if (tank.start && tank.state === 'Idle') tank.state = 'Filling';
  tank.start = false;
  if (tank.state === 'Filling') {
    if (tank.invalid) {
      tank.state = 'Fault';
    } else if (missingFeedback.checked) {
      tank.wait += 1;
      if (tank.wait >= 3) tank.state = 'Fault';
    } else {
      tank.wait = 0;
      tank.level = Math.min(100, tank.level + 10);
      if (tank.level >= 70) tank.state = 'Complete';
    }
  }
  tank.inlet = tank.state === 'Filling';
  tank.feedback = tank.inlet && !missingFeedback.checked;
  record();
}

document.querySelector('#start-fill').addEventListener('click', () => {
  if (tank.state === 'Idle') {
    tank.start = true;
    status.textContent = 'Fill requested. Advance one second to evaluate.';
  } else {
    status.textContent = 'A fill request can start from Idle. Reset to start another run.';
  }
});
document.querySelector('#step-tank').addEventListener('click', step);
document.querySelector('#reset-tank').addEventListener('click', reset);
document.querySelector('#reset-fault').addEventListener('click', () => {
  if (tank.state !== 'Fault') {
    status.textContent = 'There is no fault to reset.';
    return;
  }
  if (invalidLevel.checked || missingFeedback.checked) {
    status.textContent = 'Clear the injected faults before resetting.';
    return;
  }
  tank.invalid = false;
  tank.wait = 0;
  tank.state = 'Idle';
  record();
});
reset();
