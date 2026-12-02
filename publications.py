"""Editorial material for the case-study and study-guide pages."""

CASES = [
    (
        "hmi-role-mapping", "PLC / HMI",
        "Login succeeds, but the HMI role is missing",
        "Isolate authentication, directory lookup, and role mapping with a pair of training accounts.",
        """<h2>Situation</h2>
<p>On a fictional training HMI, a test operator can sign in and read the tank level. The controls reserved for the operator role stay disabled. A second test account can also sign in but is supposed to have view-only access.</p>
<h2>Investigation</h2>
<p>Track identity, group membership, and the resulting HMI role as three separate observations. With a read-only directory test account, compare the group returned for each user against the configured HMI mapping.</p>
<table><caption>Illustrative observations</caption><thead><tr><th scope="col">Check</th><th scope="col">Observation</th><th scope="col">What it narrows down</th></tr></thead>
<tbody><tr><td>Sign-in</td><td>Both accounts authenticate</td><td>Both passwords are accepted in this exercise</td></tr>
<tr><td>Group lookup</td><td>Operator belongs to <code>LAB_Operators</code></td><td>The group is returned for the expected user</td></tr>
<tr><td>Role assignment</td><td>Mapping still points to <code>LAB_Operators_Old</code></td><td>The HMI has no matching role rule for the returned group</td></tr></tbody></table>
<h2>Resolution and verification</h2>
<p>Update the simulated HMI rule to reference the correct group. Start fresh sessions so each role is evaluated again. Verify that the test operator sees the simulated control and the viewer still sees a read-only display. Verify that signing out clears the operator session. Record the checks against the expected roles for both accounts.</p>
<p><strong>Try it.</strong> Where would you look first if the sign-in succeeds and group lookup returns no memberships?</p><details><summary>Show answer</summary><p>If group lookup returns no memberships, test the lookup scope, permissions, and filter before changing the HMI mapping. Successful sign-in confirms only the authentication step.</p></details>""",
    ),
    (
        "ot-network-translated-path", "OT networking",
        "A translated address responds, but HMI data stays stale",
        "Trace a monitoring connection through a fictional NAT mapping and verify fresh controller data.",
        """<h2>Situation</h2>
<p>A simulated HMI reads a controller through a static one-to-one NAT mapping. The controller uses <code>192.0.2.10</code> in the machine cell and appears as <code>198.51.100.10</code> on the supervisory side. Both addresses are reserved for documentation. The supervisory test workstation can ping the translated address, but the HMI level display is stale.</p>
<h2>Investigation</h2>
<ol><li>Verify that the simulated controller updates a training heartbeat tag locally. Record its value, timestamp, and quality.</li>
<li>From the permitted supervisory side, check whether the intended application can read that same tag using the translated endpoint.</li>
<li>Compare the working endpoint with the HMI connection configuration. The fictional monitoring client was still pointed at the machine-side address while the workstation test used the translated address.</li></ol>
<h2>Resolution and verification</h2>
<p>Point the simulated HMI connection at the translated endpoint using the approved training configuration. Check that the application reports good data quality and that the heartbeat updates across three consecutive samples. Pause the simulated data publisher and verify that the HMI marks the display stale within its configured timeout. Resume publishing and confirm recovery.</p>
<p><strong>Try it.</strong> The connection reports good quality, but the heartbeat never increments. What would you check?</p><details><summary>Show answer</summary><p>If the connection reports good quality but the heartbeat never increments, compare the source tag value, display binding, and timestamps. An ICMP reply alone establishes none of those application checks.</p></details>""",
    ),
    (
        "validation-alarm-timing", "Commissioning and validation",
        "Turn an alarm timing requirement into test evidence",
        "Write a measurable OQ test, record trial results, and handle a missed acceptance limit.",
        """<h2>Situation</h2>
<p>In a fictional operational qualification (OQ), <code>LAB-ALM-01</code> requires the HMI to show a high-level alarm within 2.0 seconds of the simulated input changing. All three trials must meet the limit. The timestamps below share the same simulation clock.</p>
<h2>Test design</h2>
<p>Start each trial with the input clear and the alarm inactive. Set the input and record when it changes and when the HMI first displays the active alarm. Subtract the input time from the display time. Clear the input and verify the alarm returns to normal before repeating.</p>
<table><caption>Fictional execution record</caption><thead><tr><th scope="col">Trial</th><th scope="col">Input</th><th scope="col">Display</th><th scope="col">Elapsed</th><th scope="col">Result</th></tr></thead>
<tbody><tr><td>1</td><td>10.0 s</td><td>11.4 s</td><td>1.4 s</td><td>Pass</td></tr>
<tr><td>2</td><td>20.0 s</td><td>22.3 s</td><td>2.3 s</td><td>Fail</td></tr>
<tr><td>3</td><td>30.0 s</td><td>31.2 s</td><td>1.2 s</td><td>Pass</td></tr></tbody></table>
<h2>Disposition</h2>
<p>The run fails the stated rule because trial 2 exceeds the limit. Retain the original record and open a deviation with the observed delay, affected requirement, and build identifiers. Compare the input event, the application’s acquisition time, and the HMI’s display event before proposing a correction. Record any approved retest as a new run linked to the deviation.</p>
<p><strong>Try it.</strong> Calculate the mean delay. Does it change the test result?</p><details><summary>Show answer</summary><p>The mean is about 1.63 seconds. The acceptance rule applies to each trial, so the mean cannot establish a pass.</p></details>""",
    ),
]

STUDY_GROUPS = [
    (
        "signals", "Signals and PLC logic",
        """<p>Start an I/O list with tag, direction, signal type, engineering units, and behavior on bad quality. A discrete input has two logical states. An analog input represents a measurement across a calibrated range.</p>
<p>For a valid linear 4–20 mA level signal configured for 0–100%, calculate <code>(current − 4 mA) ÷ 16 mA × 100%</code>. At 14.4 mA the indicated level is 65%. Verify the channel’s quality before using the scaled value in control decisions.</p>
<p>A PLC evaluates inputs and logic on its configured task schedule. Write a permissive as a short Boolean rule, then test each condition separately. For <code>FillRequest AND LevelValid AND BelowTarget</code>, exactly one of the eight input combinations enables the command.</p>
<p><strong>Quick check.</strong> What level does 18.4 mA indicate, and what happens to the fill command if signal quality becomes invalid?</p><details><summary>Show answer</summary><p>At 18.4 mA the level is 90%. If measurement quality is invalid, the training rule removes the fill command even with an outstanding request.</p></details>""",
        "io",
    ),
    (
        "operator", "Operator information and troubleshooting",
        """<p>Track the operator request, controller command, equipment feedback, and measured process response as separate signals. An alarm acknowledgment records that a person saw the alarm. The alarm can remain active after acknowledgment until its condition clears.</p>
<p>For a frozen display, start with the last known good timestamp. Compare the source, the application’s received tag, and the value shown on screen. Narrowing the last point with current data gives you a specific next test.</p>
<p><strong>Quick check.</strong> What should you inspect if both the source and received tag update, but the display stays static?</p><details><summary>Show answer</summary><p>If the source and received tag update but the displayed value is static, start with the display binding or refresh behavior. Preserve the observed timestamps when documenting the finding.</p></details>""",
        "hmi",
    ),
    (
        "test", "Feedback, testing, and evidence",
        """<p>Read a process trend in terms of setpoint, measured value, and controller output. If a tank setpoint is 60% and the trend peaks at 65%, the peak is five percentage points above target. Record the time and units alongside the value.</p>
<p>Write the requirement before the test. State the initial condition, action, measurable acceptance limit, and evidence to retain. Record observed results separately from expectations so a second reader can replay the test.</p>
<p><strong>Quick check.</strong> In a three-trial drill with a 2.0-second per-trial limit, two alarms display on time and one takes 2.3 seconds. How should you record the overall result?</p><details><summary>Show answer</summary><p>For a drill that requires each of three alarms to display within 2.0 seconds, a single trial at 2.3 seconds fails the rule. Preserve that trial and document any retest separately.</p></details>""",
        "validation",
    ),
]
