// State
let currentPayload = '';
let currentMac     = '';
let tamperedPayload = '';

function showTab(id) {
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  event.target.classList.add('active');
}

function showResult(id, text, type = 'info') {
  const el = document.getElementById(id);
  el.className = `result-box ${type}`;
  el.textContent = text;
}

async function post(url, data) {
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  return r.json();
}

// ===================== PART A =====================

async function doLogin() {
  const username = document.getElementById('username').value.trim();
  const role     = document.getElementById('role').value.trim();
  if (!username || !role) { showResult('loginResult', 'Please enter username and role.', 'error'); return; }

  showResult('loginResult', 'Logging in...', 'info');
  const res = await post('/api/login', { username, role });

  if (res.success) {
    currentPayload = res.cookie_payload;
    currentMac     = res.mac_tag;
    showResult('loginResult',
      `✅ ${res.message}\n\n` +
      `📦 Cookie Payload:\n${res.cookie_payload}\n\n` +
      `🔑 MAC Tag:\n${res.mac_tag}`,
      'success'
    );
  } else {
    showResult('loginResult', `❌ ${res.message}`, 'error');
  }
}

async function doVerifyCookie(useTampered) {
  if (!currentPayload) { showResult('verifyResult', '⚠️ Login first!', 'warning'); return; }
  const res = await post('/api/verify-cookie', { payload: currentPayload, mac: currentMac });
  showResult('verifyResult',
    res.success
      ? `✅ ${res.message}\n\nUsername : ${res.data?.username}\nRole     : ${res.data?.role}`
      : `❌ ${res.message}`,
    res.success ? 'success' : 'error'
  );
}

async function doTamper() {
  if (!currentPayload) { showResult('tamperResult', '⚠️ Login first!', 'warning'); return; }
  const newRole = document.getElementById('hackerRole').value.trim() || 'admin';
  const res = await post('/api/tamper-cookie', { payload: currentPayload, mac: currentMac, new_role: newRole });

  tamperedPayload = res.tampered_payload;
  showResult('tamperResult',
    `🔴 Hacker changed role: "${res.old_role}" → "${res.new_role}"\n\n` +
    `📦 Tampered Cookie:\n${res.tampered_payload}\n\n` +
    `🔑 Old MAC (reused):\n${res.mac_reused}`,
    'warning'
  );
}

async function doVerifyTampered() {
  if (!tamperedPayload) { showResult('tamperVerifyResult', '⚠️ Tamper the cookie first!', 'warning'); return; }
  const res = await post('/api/verify-cookie', { payload: tamperedPayload, mac: currentMac });
  showResult('tamperVerifyResult',
    res.success
      ? `🚨 SECURITY BREACH: ${res.message}`
      : `🛡️ Tampering Detected!\n\n❌ ${res.message}\n\nThe server rejected the tampered cookie. Role elevation BLOCKED!`,
    res.success ? 'error' : 'success'
  );
}

// ===================== PART B =====================

async function doGenerateKeys() {
  showResult('keysResult', 'Generating RSA-2048 key pair...', 'info');
  const res = await post('/api/generate-keys', {});
  showResult('keysResult',
    res.success
      ? `✅ ${res.message}\n\nPublic Exponent (e) : ${res.e}\nKey Size            : ${res.n_bits} bits\nModulus Preview (n) : ${res.n_preview}`
      : `❌ ${res.message}`,
    res.success ? 'success' : 'error'
  );
}

async function doSignFile() {
  const content = document.getElementById('fileContent').value.trim();
  if (!content) { showResult('signResult', '⚠️ Enter file content first!', 'warning'); return; }

  showResult('signResult', 'Signing file...', 'info');
  const res = await post('/api/sign-file', { content });
  showResult('signResult',
    res.success
      ? `✅ ${res.message}\n\nSignature Length : ${res.signature_length} bytes\nSignature (hex)  : ${res.signature_hex}`
      : `❌ ${res.message}`,
    res.success ? 'success' : 'error'
  );

  // بعد التوقيع، حط نفس المحتوى في Step 4 عشان الهاكر يعدل عليه
  if (res.success) {
    document.getElementById('tamperedContent').value = content;
  }
}

async function doVerifyFile(useTampered) {
  const content = useTampered
    ? document.getElementById('tamperedContent').value.trim()
    : document.getElementById('fileContent').value.trim();

  const res = await post('/api/verify-file', { content });
  const target = useTampered ? 'tamperFileResult' : 'verifyFileResult';

  showResult(target,
    res.success
      ? `✅ ${res.message}`
      : `❌ ${res.message}`,
    res.success ? 'success' : 'error'
  );
}

// ===================== BONUS =====================

async function doBonus() {
  const btn = document.querySelector('.btn.bonus-btn');
  btn.textContent = '⏳ Running attacks...';
  btn.disabled = true;
  showResult('bonusResult', 'Generating RSA key pair and running attacks...', 'info');

  const res = await post('/api/bonus-attacks', {});

  btn.textContent = '▶ Run Key Substitution Attacks';
  btn.disabled = false;

  const box = document.getElementById('bonusResult');
  box.className = 'result-box info';
  box.innerHTML = `
<div>
  <strong style="color:#ffd54f">Setup</strong><br/>
  Original Message : "${res.original_msg}"<br/>
  Fake Message     : "${res.fake_msg}"<br/>
  Victim n bits    : ${res.n_victim_bits}<br/>
  Signature (s)    : ${res.s_preview}
</div>

<div class="attack-block" style="background:#1a1000;margin-top:12px">
  <h3>Attack 1: Key Substitution Attack (KSA)</h3>
  <p>Forged e' = ${res.ksa.e}</p>
  <p>Forged n' = ${res.ksa.n_preview}</p>
  <p class="${res.ksa.success ? 'tag-success' : 'tag-fail'}">
    ${res.ksa.success ? '✅ KSA SUCCESS' : '❌ KSA FAILED'}
  </p>
  <p>${res.ksa.explanation}</p>
</div>

<div class="attack-block" style="background:#1a0010;margin-top:12px">
  <h3>Attack 2: Message Key Substitution Attack (MKSA)</h3>
  <p>Forged e'' = ${res.mksa.e}</p>
  <p>Forged n'' = ${res.mksa.n_preview}</p>
  <p class="${res.mksa.success ? 'tag-success' : 'tag-fail'}">
    ${res.mksa.success ? '✅ MKSA SUCCESS' : '❌ MKSA FAILED'}
  </p>
  <p>${res.mksa.explanation}</p>
</div>

<div style="margin-top:12px;padding:10px;background:#0a0a1a;border-radius:6px;color:#90caf9">
  <strong>🔒 Vulnerability & Prevention:</strong><br/>
  ${res.vulnerability}
</div>
  `;
}
