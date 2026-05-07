/* ══ Dark/Light Mode Toggle ══════════════════════════════ */
(function () {
  const root = document.documentElement;
  const savedTheme = localStorage.getItem('theme') || 'light';
  root.setAttribute('data-theme', savedTheme);

  document.addEventListener('DOMContentLoaded', function () {
    const btn = document.getElementById('theme-toggle');
    if (!btn) return;
    btn.textContent = root.getAttribute('data-theme') === 'dark' ? '☀️' : '🌙';
    btn.addEventListener('click', function () {
      const cur = root.getAttribute('data-theme');
      const next = cur === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
      btn.textContent = next === 'dark' ? '☀️' : '🌙';
    });
  });
})();

/* ══ Dynamic Form Sections ══════════════════════════════ */
let skillCount = 0, eduCount = 0, expCount = 0, projCount = 0, certCount = 0;

function addSkill(value = '') {
  const c = document.getElementById('skillsContainer');
  const i = skillCount++;
  const d = document.createElement('div');
  d.className = 'row gap-1 mb-1 skill-row';
  d.innerHTML = `
    <input type="text" name="skills[]" class="form-control" placeholder="e.g. JavaScript" value="${esc(value)}" style="flex:1">
    <button type="button" class="btn btn-danger btn-sm" onclick="this.closest('.skill-row').remove()">✕</button>
  `;
  c.appendChild(d);
}

function addEducation(data = {}) {
  const c = document.getElementById('educationContainer');
  const i = eduCount++;
  // bump the hidden count
  document.getElementById('edu_count').value = i + 1;
  const d = document.createElement('div');
  d.className = 'form-section';
  d.innerHTML = `
    <div class="flex-between mb-2"><strong>Education #${i+1}</strong><button type="button" class="btn btn-danger btn-sm" onclick="this.closest('.form-section').remove()">✕ Remove</button></div>
    <div class="grid-2">
      <div class="form-group"><label class="form-label">School/University</label><input type="text" name="edu_school_${i}" class="form-control" value="${esc(data.school||'')}" placeholder="MIT"></div>
      <div class="form-group"><label class="form-label">Degree</label><input type="text" name="edu_degree_${i}" class="form-control" value="${esc(data.degree||'')}" placeholder="Bachelor of Science"></div>
      <div class="form-group"><label class="form-label">Field of Study</label><input type="text" name="edu_field_${i}" class="form-control" value="${esc(data.field||'')}" placeholder="Computer Science"></div>
      <div class="form-group"><label class="form-label">Graduation Year</label><input type="text" name="edu_year_${i}" class="form-control" value="${esc(data.year||'')}" placeholder="2024"></div>
    </div>
    <div class="form-group"><label class="form-label">Additional Details</label><textarea name="edu_details_${i}" class="form-control" rows="2" placeholder="GPA, honors, etc.">${esc(data.details||'')}</textarea></div>
  `;
  c.appendChild(d);
  syncCounts();
}

function addExperience(data = {}) {
  const c = document.getElementById('experienceContainer');
  const i = expCount++;
  const d = document.createElement('div');
  d.className = 'form-section';
  d.innerHTML = `
    <div class="flex-between mb-2"><strong>Experience #${i+1}</strong><button type="button" class="btn btn-danger btn-sm" onclick="this.closest('.form-section').remove()">✕ Remove</button></div>
    <div class="grid-2">
      <div class="form-group"><label class="form-label">Job Title</label><input type="text" name="exp_title_${i}" class="form-control" value="${esc(data.jobTitle||'')}" placeholder="Software Engineer"></div>
      <div class="form-group"><label class="form-label">Company</label><input type="text" name="exp_company_${i}" class="form-control" value="${esc(data.company||'')}" placeholder="Google"></div>
      <div class="form-group"><label class="form-label">Start Date</label><input type="text" name="exp_start_${i}" class="form-control" value="${esc(data.startDate||'')}" placeholder="Jan 2022"></div>
      <div class="form-group"><label class="form-label">End Date</label><input type="text" name="exp_end_${i}" class="form-control" value="${esc(data.endDate||'')}" placeholder="Present"></div>
    </div>
    <div class="form-group"><label class="form-label">Location</label><input type="text" name="exp_location_${i}" class="form-control" value="${esc(data.location||'')}" placeholder="San Francisco, CA"></div>
    <div class="form-group"><label class="form-label">Description</label><textarea name="exp_desc_${i}" class="form-control" rows="3" placeholder="Describe your role, responsibilities and achievements...">${esc(data.description||'')}</textarea></div>
  `;
  c.appendChild(d);
  syncCounts();
}

function addProject(data = {}) {
  const c = document.getElementById('projectsContainer');
  const i = projCount++;
  const d = document.createElement('div');
  d.className = 'form-section';
  d.innerHTML = `
    <div class="flex-between mb-2"><strong>Project #${i+1}</strong><button type="button" class="btn btn-danger btn-sm" onclick="this.closest('.form-section').remove()">✕ Remove</button></div>
    <div class="grid-2">
      <div class="form-group"><label class="form-label">Project Title</label><input type="text" name="proj_title_${i}" class="form-control" value="${esc(data.title||'')}" placeholder="My Awesome App"></div>
      <div class="form-group"><label class="form-label">Project URL</label><input type="url" name="proj_url_${i}" class="form-control" value="${esc(data.url||'')}" placeholder="https://github.com/..."></div>
    </div>
    <div class="form-group"><label class="form-label">Description</label><textarea name="proj_desc_${i}" class="form-control" rows="2" placeholder="What did you build?">${esc(data.description||'')}</textarea></div>
  `;
  c.appendChild(d);
  syncCounts();
}

function addCertification(data = {}) {
  const c = document.getElementById('certsContainer');
  const i = certCount++;
  const d = document.createElement('div');
  d.className = 'form-section';
  d.innerHTML = `
    <div class="flex-between mb-2"><strong>Certification #${i+1}</strong><button type="button" class="btn btn-danger btn-sm" onclick="this.closest('.form-section').remove()">✕ Remove</button></div>
    <div class="grid-2">
      <div class="form-group"><label class="form-label">Certification Name</label><input type="text" name="cert_name_${i}" class="form-control" value="${esc(data.name||'')}" placeholder="AWS Solutions Architect"></div>
      <div class="form-group"><label class="form-label">Issuing Organization</label><input type="text" name="cert_org_${i}" class="form-control" value="${esc(data.organization||'')}" placeholder="Amazon Web Services"></div>
    </div>
    <div class="form-group"><label class="form-label">Date Obtained</label><input type="text" name="cert_date_${i}" class="form-control" value="${esc(data.date||'')}" placeholder="March 2024"></div>
  `;
  c.appendChild(d);
  syncCounts();
}

function syncCounts() {
  const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.value = val; };
  setVal('edu_count',  document.querySelectorAll('#educationContainer  .form-section').length);
  setVal('exp_count',  document.querySelectorAll('#experienceContainer .form-section').length);
  setVal('proj_count', document.querySelectorAll('#projectsContainer   .form-section').length);
  setVal('cert_count', document.querySelectorAll('#certsContainer      .form-section').length);
}

// Escape HTML values
function esc(v) {
  if (!v) return '';
  return String(v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

/* ══ CV Print / Download ════════════════════════════════ */
function printCV() { window.print(); }
function downloadPDF() { window.print(); }
function editCV() { window.location.href = '/form'; }

/* ══ Auto-submit form count sync before submit ══════════ */
document.addEventListener('DOMContentLoaded', function () {
  const form = document.getElementById('cvForm');
  if (form) {
    form.addEventListener('submit', function() { syncCounts(); });
  }
});
