// Toggle Click Functionality for Accordion Sections
function toggleAccordion(contentId, iconId) {
    const content = document.getElementById(contentId);
    const icon = document.getElementById(iconId);

    if (content.classList.contains('active')) {
        content.classList.remove('active');
        icon.innerText = '▼';
    } else {
        content.classList.add('active');
        icon.innerText = '▲';
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const dropArea = document.getElementById('drop-area');
    const fileInput = document.getElementById('resume-input');
    const fileInfo = document.getElementById('file-info');
    const analyzeBtn = document.getElementById('analyze-btn');
    const roleSelect = document.getElementById('job-role');

    // 1. Handle file selection from phone/laptop file picker
    if (fileInput) {
        fileInput.addEventListener('change', handleFileSelect);
    }

    function handleFileSelect() {
        if (fileInput.files && fileInput.files.length > 0) {
            const file = fileInput.files[0];

            // Verify PDF file extension
            if (!file.name.toLowerCase().endsWith('.pdf') && file.type !== 'application/pdf') {
                alert('Please upload a PDF file.');
                fileInput.value = '';
                fileInfo.innerText = '';
                if (analyzeBtn) analyzeBtn.disabled = true;
                return;
            }

            fileInfo.innerText = `Selected File: ${file.name}`;
            if (analyzeBtn) analyzeBtn.disabled = false;
        } else {
            fileInfo.innerText = '';
            if (analyzeBtn) analyzeBtn.disabled = true;
        }
    }

    // 2. Handle Drag and Drop for desktop browsers
    if (dropArea) {
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropArea.addEventListener(eventName, (e) => e.preventDefault(), false);
        });

        dropArea.addEventListener('drop', (e) => {
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                handleFileSelect();
            }
        });
    }

    // 3. Handle Analyze Button Click
    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', async () => {
            const file = fileInput.files[0];
            if (!file) {
                alert('Please select a PDF resume file first.');
                return;
            }

            const formData = new FormData();
            formData.append('resume', file);
            formData.append('target_role', roleSelect ? roleSelect.value : 'software_developer');

            const btnText = document.getElementById('btn-text');
            if (btnText) btnText.innerText = 'Analyzing...';
            analyzeBtn.disabled = true;

            // Automatically detect host IP (works on both Laptop & Mobile)
            const host = window.location.hostname || '127.0.0.1';
            const backendUrl = `http://${host}:5000/api/analyze`;

            try {
                const response = await fetch(backendUrl, {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                if (response.ok) {
                    displayResults(data);
                } else {
                    alert('Error: ' + (data.error || 'Failed to process resume.'));
                }
            } catch (error) {
                console.error('Fetch Error:', error);
                alert('Cannot connect to backend server. Make sure app.py is running.');
            } finally {
                if (btnText) btnText.innerText = 'Analyze Resume';
                analyzeBtn.disabled = false;
            }
        });
    }

    // 4. Render Analysis Results
    function displayResults(data) {
        const resultsSection = document.getElementById('results-section');
        if (resultsSection) resultsSection.classList.remove('hidden');

        // Match Score
        const scoreVal = document.getElementById('score-value');
        if (scoreVal) scoreVal.innerText = `${data.score || 0}/100`;

        // Contact Information Checks
        const contactContainer = document.getElementById('contact-container');
        if (contactContainer) {
            contactContainer.innerHTML = '';
            const contact = data.contact_info || {};

            const fields = [
                { label: 'Email', value: contact.email, icon: '📧' },
                { label: 'Phone', value: contact.phone, icon: '📞' },
                { label: 'LinkedIn', value: contact.linkedin, icon: '💼' },
                { label: 'GitHub', value: contact.github, icon: '🔗' }
            ];

            fields.forEach(f => {
                if (f.value) {
                    contactContainer.innerHTML += `
                        <div class="contact-item found">
                            <span>✔ ${f.icon} <strong>${f.label}:</strong> ${f.value}</span>
                        </div>`;
                } else {
                    contactContainer.innerHTML += `
                        <div class="contact-item missing">
                            <span>✖ ${f.icon} <strong>${f.label}:</strong> Missing</span>
                        </div>`;
                }
            });
        }

        // Format & Structure Checks
        const formatContainer = document.getElementById('format-container');
        if (formatContainer) {
            formatContainer.innerHTML = '';
            const format = data.format_checks || {};

            const formatItems = [
                { label: 'Education Section Header', status: format.has_education },
                { label: 'Projects Section Header', status: format.has_projects },
                { label: 'Technical Skills Header', status: format.has_skills },
                { label: 'Experience / Internships Header', status: format.has_experience },
                { label: 'Appropriate Word Count Length', status: format.good_length }
            ];

            formatItems.forEach(item => {
                if (item.status) {
                    formatContainer.innerHTML += `
                        <div class="contact-item found">
                            <span>✔ <strong>${item.label}:</strong> Correct Structure</span>
                        </div>`;
                } else {
                    formatContainer.innerHTML += `
                        <div class="contact-item missing">
                            <span>✖ <strong>${item.label}:</strong> Missing / Improper</span>
                        </div>`;
                }
            });
        }

        // Detected Benchmark Skills
        const skillsContainer = document.getElementById('skills-container');
        if (skillsContainer) {
            skillsContainer.innerHTML = '';
            if (data.skills && data.skills.length > 0) {
                data.skills.forEach(skill => {
                    skillsContainer.innerHTML += `<span class="tag skill-tag">${skill}</span>`;
                });
            } else {
                skillsContainer.innerHTML = '<span>No benchmark skills detected.</span>';
            }
        }

        // Missing Target Skills
        const missingContainer = document.getElementById('missing-container');
        if (missingContainer) {
            missingContainer.innerHTML = '';
            if (data.missing_skills && data.missing_skills.length > 0) {
                data.missing_skills.forEach(skill => {
                    missingContainer.innerHTML += `<span class="tag missing-tag">${skill}</span>`;
                });
            } else {
                missingContainer.innerHTML = '<span style="color: #34d399;">Great job! No key skill gaps found for this role.</span>';
            }
        }

        // Interviewer Review & Suggestions
        const improvementsContainer = document.getElementById('improvements-container');
        if (improvementsContainer) {
            let html = '';
            const contact = data.contact_info || {};

            html += `<div class="review-box">
                <h4 style="color: #34d399;">🟢 Strengths Found</h4>
                <ul>`;
            if (data.skills && data.skills.length > 0) {
                html += `<li>Detected essential skills: <strong>${data.skills.join(', ')}</strong>.</li>`;
            }
            if (contact.email || contact.phone) {
                html += `<li>Candidate contact communication lines are established.</li>`;
            }
            html += `</ul></div>`;

            html += `<div class="review-box">
                <h4 style="color: #f87171;">🔴 Missing Essentials</h4>
                <ul>`;
            if (!contact.linkedin) html += `<li>LinkedIn professional profile is missing.</li>`;
            if (!contact.github) html += `<li>GitHub / Portfolio repository link is missing.</li>`;
            if (data.missing_skills && data.missing_skills.length > 0) {
                html += `<li>Target skill gaps for <strong>${data.target_role || 'role'}</strong>: <strong>${data.missing_skills.join(', ')}</strong>.</li>`;
            }
            html += `</ul></div>`;

            html += `<div class="review-box">
                <h4 style="color: #60a5fa;">💡 Actionable Improvements</h4>
                <ul>`;
            if (data.suggestions && data.suggestions.length > 0) {
                data.suggestions.forEach(item => {
                    const cleanText = item.replace(/\*\*/g, '');
                    html += `<li>${cleanText}</li>`;
                });
            } else {
                html += `<li>Ensure your resume highlights quantitative project metrics.</li>`;
            }
            html += `</ul></div>`;

            improvementsContainer.innerHTML = html;
        }

        // Open first section automatically
        const contactContent = document.getElementById('contact-content');
        const contactIcon = document.getElementById('contact-icon');
        if (contactContent) contactContent.classList.add('active');
        if (contactIcon) contactIcon.innerText = '▲';
    }
});