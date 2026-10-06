let currentResults = null;

document.getElementById('fastaFile').addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        document.getElementById('fileName').textContent = file.name;
    }
});

async function analyzeSequence() {
    const fileInput = document.getElementById('fastaFile');
    const sequenceInput = document.getElementById('sequenceInput').value.trim();
    
    if (!fileInput.files.length && !sequenceInput) {
        alert('Please upload a file or enter a sequence');
        return;
    }

    const button = document.querySelector('.analyze-btn button');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    
    button.disabled = true;
    button.textContent = 'Analyzing...';
    loading.style.display = 'block';
    results.style.display = 'none';

    let content = sequenceInput;

    if (fileInput.files.length) {
        content = await readFile(fileInput.files[0]);
    }

    try {
        const isFileUpload = fileInput.files.length > 0;
        const payload = isFileUpload ? { file_content: content } : { sequence: content };
        
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (response.ok) {
            currentResults = data;
            displayResults(data);
            results.style.display = 'block';
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        alert('Error analyzing sequence: ' + error.message);
    } finally {
        loading.style.display = 'none';
        button.disabled = false;
        button.textContent = 'Analyze';
    }
}

function readFile(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = reject;
        reader.readAsText(file);
    });
}

function displayResults(data) {
    const intersection = data.intersection;
    
    document.getElementById('safeCount').textContent = intersection.safe_peptides;
    document.getElementById('conditionalCount').textContent = intersection.conditionally_safe_peptides;
    document.getElementById('unsafeCount').textContent = intersection.not_safe_peptides;
    document.getElementById('totalCount').textContent = intersection.total_unique_peptides;

    const totalCriteria = intersection.total_unique_peptides * 6;
    const passedCriteria = (intersection.safe_peptides * 6) + (intersection.conditionally_safe_peptides * 3);
    const criteriaScore = totalCriteria > 0 ? Math.round((passedCriteria / totalCriteria) * 100) : 0;
    
    const summaryHtml = `
        <div class="overall-summary">
            <div class="summary-card safe">
                <h3>Safe Peptides</h3>
                <div class="summary-number" id="safeCountDisplay">${intersection.safe_peptides}</div>
                <div class="summary-criteria">${intersection.safe_peptides * 6} / ${totalCriteria} criteria passed</div>
            </div>
            <div class="summary-card conditional">
                <h3>Conditionally Safe</h3>
                <div class="summary-number" id="conditionalCountDisplay">${intersection.conditionally_safe_peptides}</div>
                <div class="summary-criteria">${intersection.conditionally_safe_peptides * 3} / ${totalCriteria} criteria passed</div>
            </div>
            <div class="summary-card unsafe">
                <h3>Not Safe</h3>
                <div class="summary-number" id="unsafeCountDisplay">${intersection.not_safe_peptides}</div>
                <div class="summary-criteria">${intersection.not_safe_peptides * 0} / ${totalCriteria} criteria passed</div>
            </div>
            <div class="summary-card total">
                <h3>Total Unique Peptides</h3>
                <div class="summary-number" id="totalCountDisplay">${intersection.total_unique_peptides}</div>
            </div>
        </div>
        <div class="criteria-score">
            <h3>Overall Criteria Score</h3>
            <div class="score-value" style="font-size: 3em; color: ${criteriaScore >= 80 ? '#4CAF50' : (criteriaScore >= 50 ? '#FF9800' : '#F44336')}">${criteriaScore}%</div>
            <p style="color: #888; margin-top: 5px;">Based on 6 safety criteria: AMPlify (AMP), HemoPI2 (Non-Hemolytic), ToxiPep (Non-Toxic), ToxinPred3 (Non-Toxic), MACREL (Activity & Hemolysis)</p>
        </div>
    `;
    
    document.querySelector('.overall-summary').innerHTML = summaryHtml.replace('id="safeCountDisplay"', 'id="safeCount"')
        .replace('id="conditionalCountDisplay"', 'id="conditionalCount"')
        .replace('id="unsafeCountDisplay"', 'id="unsafeCount"')
        .replace('id="totalCountDisplay"', 'id="totalCount"');

    displayVennDiagram(intersection);
    displayTools(data.results);
    displayPeptides(data.results);
}

function displayVennDiagram(intersection) {
    const total = intersection.total_unique_peptides;
    const safe = intersection.safe_peptides;
    const conditional = intersection.conditionally_safe_peptides;
    const unsafe = intersection.not_safe_peptides;

    let vennHtml = `
        <svg id="vennDiagram" viewBox="0 0 300 300" width="300" height="300">
            <circle cx="100" cy="150" r="80" fill="#4CAF50" opacity="0.6" />
            <circle cx="200" cy="150" r="80" fill="#FF9800" opacity="0.6" />
            <circle cx="150" cy="80" r="80" fill="#F44336" opacity="0.6" />
            
            <text x="50" y="250" text-anchor="middle" fill="white" font-weight="bold">Safe: ${safe}</text>
            <text x="250" y="250" text-anchor="middle" fill="white" font-weight="bold">Conditional: ${conditional}</text>
            <text x="150" y="30" text-anchor="middle" fill="white" font-weight="bold">Unsafe: ${unsafe}</text>
            
            <text x="150" y="200" text-anchor="middle" fill="#333" font-size="14" font-weight="bold">
                Total: ${total} peptides
            </text>
        </svg>
    `;

    document.querySelector('.venn-chart').innerHTML = vennHtml;
}

function displayTools(results) {
    let toolsHtml = '';
    
    const tools = {
        'HemoPI2': { name: 'HemoPI2', color: '#9C27B0', icon: 'fa-dna' },
        'ToxiPep': { name: 'ToxiPep', color: '#E91E63', icon: 'fa-biohazard' },
        'ToxinPred3': { name: 'ToxinPred3', color: '#FF5722', icon: 'fa-exclamation-triangle' },
        'MACREL': { name: 'MACREL', color: '#2196F3', icon: 'fa-network-wired' },
        'AMPlify': { name: 'AMPlify', color: '#009688', icon: 'fa-expand' }
    };

    const toolStats = {};

    for (const tool in tools) {
        toolStats[tool] = { safe: 0, unsafe: 0 };
    }

    results.forEach(result => {
        for (const peptide in result.peptides) {
            const analysis = result.peptides[peptide].analysis;
            for (const tool in analysis) {
                const toolResult = analysis[tool];
                if (toolResult && toolResult.safe !== undefined) {
                    if (toolResult.safe) {
                        toolStats[tool].safe++;
                    } else {
                        toolStats[tool].unsafe++;
                    }
                }
            }
        }
    });

    for (const tool in toolStats) {
        const safe_count = toolStats[tool].safe;
        const unsafe_count = toolStats[tool].unsafe;
        const total = safe_count + unsafe_count;
        
        if (tool === 'AMPlify') {
            toolsHtml += `
                <div class="tool-card" style="border: 3px solid ${tools[tool].color}">
                    <h4><i class="fas ${tools[tool].icon}"></i> ${tools[tool].name}</h4>
                    <p>AMP: ${safe_count} | Non-AMP: ${unsafe_count}</p>
                    <div class="status ${safe_count >= unsafe_count ? 'safe' : 'unsafe'}">${safe_count >= unsafe_count ? 'PASS' : 'FAIL'}</div>
                </div>
            `;
        } else if (tool === 'HemoPI2') {
            toolsHtml += `
                <div class="tool-card" style="border: 3px solid ${tools[tool].color}">
                    <h4><i class="fas ${tools[tool].icon}"></i> ${tools[tool].name}</h4>
                    <p>Non-Hemolytic: ${safe_count} | Hemolytic: ${unsafe_count}</p>
                    <div class="status ${safe_count >= unsafe_count ? 'safe' : 'unsafe'}">${safe_count >= unsafe_count ? 'PASS' : 'FAIL'}</div>
                </div>
            `;
        } else if (tool === 'ToxiPep') {
            toolsHtml += `
                <div class="tool-card" style="border: 3px solid ${tools[tool].color}">
                    <h4><i class="fas ${tools[tool].icon}"></i> ${tools[tool].name}</h4>
                    <p>Non-Toxic: ${safe_count} | Toxic: ${unsafe_count}</p>
                    <div class="status ${safe_count >= unsafe_count ? 'safe' : 'unsafe'}">${safe_count >= unsafe_count ? 'PASS' : 'FAIL'}</div>
                </div>
            `;
        } else if (tool === 'ToxinPred3') {
            toolsHtml += `
                <div class="tool-card" style="border: 3px solid ${tools[tool].color}">
                    <h4><i class="fas ${tools[tool].icon}"></i> ${tools[tool].name}</h4>
                    <p>Non-Toxic: ${safe_count} | Toxic: ${unsafe_count}</p>
                    <div class="status ${safe_count >= unsafe_count ? 'safe' : 'unsafe'}">${safe_count >= unsafe_count ? 'PASS' : 'FAIL'}</div>
                </div>
            `;
        } else if (tool === 'MACREL') {
            toolsHtml += `
                <div class="tool-card" style="border: 3px solid ${tools[tool].color}">
                    <h4><i class="fas ${tools[tool].icon}"></i> ${tools[tool].name}</h4>
                    <p>Activity - AMP: ${safe_count} | Non-AMP: ${unsafe_count}</p>
                    <p>Hemolysis - Non-Hemolytic: ${safe_count} | Hemolytic: ${unsafe_count}</p>
                    <div class="status ${safe_count >= unsafe_count ? 'safe' : 'unsafe'}">${safe_count >= unsafe_count ? 'PASS' : 'FAIL'}</div>
                </div>
            `;
        }
    }

    document.getElementById('toolsGrid').innerHTML = toolsHtml;
}

function displayPeptides(results) {
    let peptidesHtml = '';
    
    const allPeptides = [];

    results.forEach(result => {
        for (const peptide in result.peptides) {
            const data = result.peptides[peptide];
            const avgSafety = data.safety.percentage;
            
            allPeptides.push({
                sequence: peptide,
                safety: data.safety.safety,
                avgSafety: avgSafety,
                safeTools: data.safety.safe_tools,
                unsafeTools: data.safety.unsafe_tools,
                analysis: data.analysis,
                occurrences: data.safety.percentage >= 50 ? 'High' : 'Low',
                sequences: data.safety.safe_tools.join(', ')
            });
        }
    });

    allPeptides.sort((a, b) => b.avgSafety - a.avgSafety);

    allPeptides.slice(0, 20).forEach(data => {
        const analysis = data.analysis;
        let toolsHtml = '';
        
        const toolsOrder = ['HemoPI2', 'AMPlify', 'ToxiPep', 'ToxinPred3', 'MACREL'];
        
        for (const tool of toolsOrder) {
            if (analysis && analysis[tool]) {
                const result = analysis[tool];
                const statusColor = result.safe ? '#4CAF50' : '#F44336';
                const passFailDisplay = `<span style="color: ${statusColor}">${result.safe ? 'PASS' : 'FAIL'}</span>`;
                
                let probInfo = '';
                if (tool === 'HemoPI2') {
                    probInfo = `Non-Hemolytic: ${(result.non_hemo_probability * 100).toFixed(2)}% | Hemolytic: ${(result.hemo_probability * 100).toFixed(2)}%`;
                } else if (tool === 'AMPlify') {
                    probInfo = `AMP: ${(result.amp_probability * 100).toFixed(2)}% | Non-AMP: ${(result.non_amp_probability * 100).toFixed(2)}%`;
                } else if (tool === 'ToxiPep') {
                    probInfo = `Non-Toxic: ${(result.non_toxic_probability * 100).toFixed(2)}% | Toxic: ${(result.probability * 100).toFixed(2)}%`;
                } else if (tool === 'ToxinPred3') {
                    probInfo = `Non-Toxic: ${(result.non_toxin_probability * 100).toFixed(2)}% | Toxic: ${(result.toxin_probability * 100).toFixed(2)}%`;
                } else if (tool === 'MACREL') {
                    probInfo = `Activity - Non-AMP: ${(result.non_amp_probability * 100).toFixed(2)}% | Hemolysis - Non-Hemolytic: ${(result.non_hemo_probability * 100).toFixed(2)}%`;
                }
                
                toolsHtml += `<div style="margin-bottom: 10px; padding: 10px; border-radius: 5px; background: rgba(0,0,0,0.02);">
                    <span style="font-weight: 600;">${tool}:</span> ${probInfo}
                    <div><strong>Status:</strong> ${passFailDisplay}</div>
                </div>`;
            }
        }

        peptidesHtml += `
            <div class="peptide-card ${data.safety === 'SAFE' ? 'safe' : (data.safety === 'CONDITIONALLY SAFE' ? 'conditionally' : 'unsafe')}">
                <h4>
                    <span class="sequence">${data.sequence}</span>
                </h4>
                <div class="tools-grid" style="display: flex; flex-direction: row; gap: 10px; margin-top: 10px;">
                    <div class="tools-column" style="flex: 1; padding: 10px; background: rgba(33, 150, 243, 0.05); border-radius: 8px;">
                        <h5 style="color: #2196F3; border-bottom: 2px solid #2196F3; padding-bottom: 5px; margin: 0;">TOOL ANALYSIS</h5>
                        ${toolsHtml}
                    </div>
                </div>
                <p style="margin-top: 10px; color: #888; font-size: 0.9em;">
                    Occurrences: ${data.occurrences} | Safety Score: ${data.avgSafety.toFixed(1)}%
                </p>
            </div>
        `;
    });

    document.getElementById('peptideList').innerHTML = peptidesHtml;
}

function downloadResults() {
    if (!currentResults) return;

    const dataStr = JSON.stringify(currentResults, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = 'safeomniamp_results.json';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}
