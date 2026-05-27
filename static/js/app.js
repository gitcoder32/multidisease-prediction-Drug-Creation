/**
 * APP - App Logic
 */

const App = {
  // Current active page
  currentPage: 'diabetes',

  // Initialize
  init() {
    this.bindEvents();
    this.updateStats();
    this.loadPage('diabetes');
  },

  bindEvents() {
    // Navigation
    document.querySelectorAll('.nav-link').forEach(link => {
      link.addEventListener('click', (e) => {
        const page = link.getAttribute('data-page');
        if (page) {
          this.loadPage(page);
          
          // Update active state
          document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
          link.classList.add('active');
        }
      });
    });

    // Slider value sync
    document.addEventListener('input', (e) => {
      if (e.target.type === 'range') {
        const valId = e.target.id + '-val';
        const valEl = document.getElementById(valId);
        if (valEl) {
          let val = e.target.value;
          // Handle decimals if needed
          if (e.target.step && e.target.step < 1) {
            val = parseFloat(val).toFixed(e.target.step.length - 2);
          }
          valEl.textContent = val;
        }
      }
    });
  },

  loadPage(pageId) {
    this.currentPage = pageId;
    
    // Hide all pages
    document.querySelectorAll('.page-content').forEach(p => p.style.display = 'none');
    
    // Show target page
    const target = document.getElementById('page-' + pageId);
    if (target) {
      target.style.display = 'block';
    }

    // Update Header Text
    const titleEl = document.getElementById('page-title');
    const subEl = document.getElementById('page-subtitle');
    const titles = {
      diabetes: { t: 'Diabetes Predictor', s: 'Analyze patient metabolic biomarkers for diabetes risk.' },
      liver: { t: 'Liver Predictor', s: 'Diagnostic assessment of liver function test parameters.' }
    };
    
    if (titleEl && titles[pageId]) titleEl.textContent = titles[pageId].t;
    if (subEl && titles[pageId]) subEl.textContent = titles[pageId].s;

    // Scroll to top
    window.scrollTo(0, 0);
  },

  async updateStats() {
    try {
      const res = await fetch('/health');
      const data = await res.json();
      if (data.status === 'ok') {
        // Update any global model stats
        const dAcc = document.getElementById('diabetes-acc');
        const lAcc = document.getElementById('liver-acc');
        if (dAcc) dAcc.textContent = data.models.diabetes.accuracy + '%';
        if (lAcc) lAcc.textContent = data.models.liver.accuracy + '%';
      }
    } catch (e) {
      console.error('Failed to load stats', e);
    }
  },

  // Generic prediction runner
  async runPrediction(type) {
    const btn = document.getElementById(`btn-predict-${type}`);
    const results = document.getElementById(`results-${type}`);
    const loader = document.getElementById(`loader-${type}`);

    if (btn) btn.disabled = true;
    if (results) results.style.display = 'none';
    if (loader) loader.style.display = 'block';

    try {
      const payload = this.getFormData(type);
      const res = await fetch(`/predict/${type}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const json = await res.json();
      
      if (json.success) {
        this.renderResults(type, json.data);
      } else {
        throw new Error(json.detail || 'Prediction failed');
      }
    } catch (e) {
      alert('Error: ' + e.message);
    } finally {
      if (btn) btn.disabled = false;
      if (loader) loader.style.display = 'none';
    }
  },

  getFormData(type) {
    if (type === 'combined') {
      const dData = this.getFormData('diabetes');
      const lData = this.getFormData('liver');
      return { diabetes: dData, liver: lData };
    }

    const data = {};
    const inputs = document.querySelectorAll(`#page-${type} [name]`);
    inputs.forEach(input => {
      const val = input.type === 'number' || input.type === 'range' || input.tagName === 'SELECT' ? parseFloat(input.value) : input.value;
      data[input.name] = val;
    });
    return data;
  },

  renderResults(type, data) {
    const container = document.getElementById(`results-${type}`);
    // No longer hiding results-container, we populate separate cards
    
    if (type === 'combined') {
      this.renderCombined(data);
    } else {
      this.renderSingle(type, data);
    }
  },

  renderSingle(type, data) {
    // 1. Risk Meter
    const probEl = document.getElementById(`${type}-prob`);
    const riskEl = document.getElementById(`${type}-risk`);
    const needleEl = document.getElementById(`${type}-needle`);

    if (probEl) probEl.textContent = data.probability_pct + '%';
    if (riskEl) {
      riskEl.textContent = data.risk_level + ' Risk';
      riskEl.className = 'risk-label ' + 'risk-' + data.risk_level.toLowerCase();
    }
    if (needleEl) needleEl.style.left = data.probability_pct + '%';

    // 1b. For liver: show detected diseases summary under risk meter
    if (type === 'liver' && data.disease_detections) {
      const riskCard = document.getElementById('risk-liver');
      let diseasesSummary = riskCard.querySelector('.diseases-summary');
      if (!diseasesSummary) {
        diseasesSummary = document.createElement('div');
        diseasesSummary.className = 'diseases-summary';
        riskCard.appendChild(diseasesSummary);
      }
      const detected = data.disease_detections.filter(d => d.detected);
      if (detected.length > 0) {
        diseasesSummary.innerHTML = `
          <div style="margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px solid var(--border);">
            <div style="font-size: 0.75rem; font-weight: 600; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem;">Conditions Detected</div>
            <div style="display: flex; flex-wrap: wrap; gap: 0.375rem;">
              ${detected.map(d => `<span class="disease-badge badge-detected" style="padding: 4px 10px; font-size: 0.7rem;">${d.name}</span>`).join('')}
            </div>
          </div>
        `;
      } else {
        diseasesSummary.innerHTML = `
          <div style="margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px solid var(--border); text-align: center;">
            <span class="disease-badge badge-clear" style="padding: 4px 12px;">No Conditions Detected</span>
          </div>
        `;
      }
    }

    // 2. Factors / Enzyme Analysis Showcase
    const factorsList = document.getElementById(`${type}-factors-list`);
    if (factorsList) {
      if (type === 'liver' && data.disease_detections) {
        // LIVER: Show 5 disease-specific detections from notebook
        const detected = data.disease_detections.filter(d => d.detected);
        factorsList.innerHTML = `
          <div class="disease-detection-list">
            ${data.disease_detections.map(d => `
              <div class="disease-item ${d.detected ? 'detected' : 'clear'}">
                <div>
                  <div class="disease-name">${d.name}</div>
                  <div class="disease-detail">${d.detail}</div>
                </div>
                <span class="disease-badge ${d.detected ? 'badge-detected' : 'badge-clear'}">
                  ${d.detected ? 'Detected' : 'Clear'}
                </span>
              </div>
            `).join('')}
          </div>
          <div style="margin-top: 0.75rem; font-size: 0.75rem; color: var(--text-muted); text-align: center;">
            ${detected.length} of 5 conditions detected &mdash; Rules from Liver RF Voting Ensemble
          </div>
        `;
      } else {
        // DIABETES: Show abnormal biomarkers + insulin level badge
        const abnormalMarkers = data.biomarkers.filter(b => b.status !== 'normal');
        if (abnormalMarkers.length > 0) {
          factorsList.innerHTML = `
            <div style="display: flex; flex-direction: column; gap: 0.75rem;">
              ${abnormalMarkers.map(b => {
                let extra = '';
                if (b.insulin_level) {
                  const lvlClass = b.insulin_level.toLowerCase();
                  extra = `<span class="insulin-badge insulin-${lvlClass}">${b.insulin_level}</span>`;
                }
                return `
                <div style="display: flex; justify-content: space-between; align-items: center; padding: 0.75rem; background: ${b.status === 'high' ? '#fef2f2' : '#fff7ed'}; border-radius: 8px; border-left: 4px solid ${b.status === 'high' ? '#ef4444' : '#ea580c'};">
                  <div>
                    <div style="font-weight: 700; font-size: 0.9rem;">${b.label}${extra}</div>
                    <div style="font-size: 0.75rem; color: ${b.status === 'high' ? '#991b1b' : '#9a3412'};">Current: ${b.value} ${b.unit} &bull; Normal: ${b.normal_low}–${b.normal_high}</div>
                  </div>
                  <span class="status-pill status-${b.status}">${b.status}</span>
                </div>`;
              }).join('')}
            </div>
          `;
        } else {
          factorsList.innerHTML = '<div style="text-align: center; color: #16a34a; margin-top: 2rem;"><i data-lucide="check-circle" style="width: 32px; height: 32px; margin-bottom: 0.5rem;"></i><p>All biomarkers within normal range.</p></div>';
          lucide.createIcons();
        }
      }
    }

    // 3. Recommendations
    const recsList = document.getElementById(`${type}-recs`);
    if (recsList) {
      recsList.innerHTML = data.recommendations.map(r => `<li>${r}</li>`).join('');
    }

    // 4. Visualization (Chart.js)
    this.renderChart(type, data.biomarkers);

    // 5. KPIs — for liver show disease KPIs, for diabetes show biomarker KPIs
    if (type === 'liver' && data.disease_detections) {
      this.renderLiverKPIs(data);
    } else {
      this.renderKPIs(type, data.biomarkers);
    }
  },

  renderChart(type, biomarkers) {
    const canvas = document.getElementById(`${type}-chart`);
    if (!canvas) return;

    // Destroy existing chart if any
    if (this.charts && this.charts[type]) {
      this.charts[type].destroy();
    }
    if (!this.charts) this.charts = {};

    const labels = biomarkers.map(b => b.label);
    const values = biomarkers.map(b => {
        // Normalize value relative to normal range for visualization
        const range = b.normal_high - b.normal_low;
        if (range === 0) return 50;
        let norm = ((b.value - b.normal_low) / range) * 50 + 25; // 50 is center
        return Math.min(Math.max(norm, 0), 100);
    });

    this.charts[type] = new Chart(canvas, {
      type: 'radar',
      data: {
        labels: labels,
        datasets: [{
          label: 'Patient Profile',
          data: values,
          backgroundColor: 'rgba(99, 102, 241, 0.2)',
          borderColor: 'rgba(99, 102, 241, 1)',
          pointBackgroundColor: 'rgba(99, 102, 241, 1)',
          pointBorderColor: '#fff',
          pointHoverBackgroundColor: '#fff',
          pointHoverBorderColor: 'rgba(99, 102, 241, 1)'
        }, {
          label: 'Normal Threshold',
          data: labels.map(() => 75), // Threshold at 75% of our normalized scale
          borderColor: 'rgba(16, 185, 129, 0.4)',
          borderDash: [5, 5],
          fill: false,
          pointRadius: 0
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          r: {
            angleLines: { display: true },
            suggestedMin: 0,
            suggestedMax: 100,
            ticks: { display: false }
          }
        },
        plugins: {
          legend: { position: 'bottom' }
        }
      }
    });
  },

  renderKPIs(type, biomarkers) {
    const kpiContainer = document.getElementById(`${type}-kpis`);
    if (!kpiContainer) return;

    const statusScore = (s) => {
      if (s === 'severe') return 4;
      if (s === 'high') return 3;
      if (s === 'mild') return 2;
      if (s === 'elevated') return 1;
      if (s === 'low') return 1;
      return 0;
    };
    const statusColor = (s) => {
      if (s === 'severe' || s === 'high') return 'var(--danger)';
      if (s === 'mild' || s === 'elevated') return 'var(--accent)';
      if (s === 'low') return '#3b82f6';
      return 'var(--secondary)';
    };

    const sorted = [...biomarkers].sort((a, b) => statusScore(b.status) - statusScore(a.status)).slice(0, 4);

    kpiContainer.innerHTML = sorted.map(b => `
      <div class="kpi-card">
        <span class="kpi-label">${b.label}</span>
        <span class="kpi-value" style="color: ${statusColor(b.status)}">
          ${b.value}
        </span>
        <span class="status-pill status-${b.status}" style="font-size: 0.6rem;">${b.status}</span>
      </div>
    `).join('');
  },

  renderLiverKPIs(data) {
    const kpiContainer = document.getElementById('liver-kpis');
    if (!kpiContainer) return;

    const detected = data.disease_detections.filter(d => d.detected);
    const diseaseColors = {
      'Fatty Liver/Hepatitis': '#ea580c',
      'Alcoholic Liver Disease': '#dc2626',
      'Jaundice/Cirrhosis': '#ca8a04',
      'Cholestasis': '#0d9488',
      'Cirrhosis': '#7c3aed',
    };

    if (detected.length > 0) {
      kpiContainer.innerHTML = detected.map(d => `
        <div class="kpi-card" style="border-left: 3px solid ${diseaseColors[d.name] || '#ef4444'};">
          <span class="kpi-label" style="font-size: 0.65rem;">${d.name}</span>
          <span class="disease-badge badge-detected" style="margin-top: 0.25rem; font-size: 0.65rem;">Detected</span>
          <div style="font-size: 0.6rem; color: var(--text-muted); margin-top: 0.25rem;">${d.detail}</div>
        </div>
      `).join('') + `
        <div class="kpi-card" style="border-left: 3px solid #1e293b;">
          <span class="kpi-label">SGOT/SGPT Ratio</span>
          <span class="kpi-value" style="color: ${data.sgot_sgpt_ratio > 2 ? 'var(--danger)' : 'var(--secondary)'}">
            ${data.sgot_sgpt_ratio}
          </span>
          <span class="status-pill ${data.sgot_sgpt_ratio > 2 ? 'status-high' : 'status-normal'}" style="font-size: 0.6rem;">
            ${data.sgot_sgpt_ratio > 2 ? '>2 (abnormal)' : 'normal'}
          </span>
        </div>
      `;
    } else {
      // No diseases detected — show key biomarker KPIs instead
      this.renderKPIs('liver', data.biomarkers);
    }
  },

  renderCombined(data) {
    // Health Score
    const scoreEl = document.getElementById('combined-health-score');
    const statusEl = document.getElementById('combined-status');
    const barEl = document.getElementById('combined-health-bar');

    if (scoreEl) scoreEl.textContent = data.health_score;
    if (statusEl) {
      const nameInput = document.getElementById('p-name-diabetes') || document.getElementById('p-name-liver');
      const name = nameInput && nameInput.value ? ` - ${nameInput.value}` : '';
      statusEl.textContent = data.overall_status + name;
      statusEl.className = 'status-badge ' + 'status-' + data.overall_status.toLowerCase().replace(' ', '-');
    }
    if (barEl) {
      barEl.style.width = data.health_score + '%';
      const hue = (data.health_score / 100) * 120;
      barEl.style.backgroundColor = `hsl(${hue}, 70%, 50%)`;
    }

    // Update risk boxes in combined view
    const dRiskC = document.getElementById('diabetes-risk-c');
    const dProbC = document.getElementById('diabetes-prob-c');
    const lRiskC = document.getElementById('liver-risk-c');
    const lProbC = document.getElementById('liver-prob-c');

    if (dRiskC) {
      dRiskC.textContent = data.diabetes.risk_level + ' Risk';
      dRiskC.className = 'risk-label ' + 'risk-' + data.diabetes.risk_level.toLowerCase();
    }
    if (dProbC) dProbC.textContent = 'Probability: ' + data.diabetes.probability_pct + '%';
    
    if (lRiskC) {
      lRiskC.textContent = data.liver.risk_level + ' Risk';
      lRiskC.className = 'risk-label ' + 'risk-' + data.liver.risk_level.toLowerCase();
    }
    if (lProbC) lProbC.textContent = 'Probability: ' + data.liver.probability_pct + '%';

    // Also render the full single results (for tables etc)
    this.renderSingle('diabetes', data.diabetes);
    this.renderSingle('liver', data.liver);
  }
};

// Start App
document.addEventListener('DOMContentLoaded', () => App.init());
