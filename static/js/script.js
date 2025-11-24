document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('prediction-form');
    const resultsSection = document.getElementById('results-section');
    const loading = document.getElementById('loading');
    const themeToggle = document.getElementById('theme-toggle');
    const body = document.body;

    // Theme Toggle
    themeToggle.addEventListener('click', () => {
        body.classList.toggle('dark-theme');
        themeToggle.textContent = body.classList.contains('dark-theme') ? '☀️' : '🌙';
    });

    // Slider Value Updates (Fixed for both sliders)
    window.updateSliderValue = function(slider) {
        let valueSpan;
        if (slider.id === 'addiction_severity') {
            valueSpan = document.getElementById('severity-value');
        } else if (slider.id === 'mental_health_score') {
            valueSpan = document.getElementById('health-value');
        }
        if (valueSpan) {
            valueSpan.textContent = slider.value;
        }
    };

    // Form Submission (Enhanced Error Handling)
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Validate form (prevent empty submits)
        const formData = new FormData(form);
        if (!formData.get('age') || !formData.get('gender') || !formData.get('drug_name') || 
            !formData.get('addiction_severity') || !formData.get('daily_usage') || 
            !formData.get('years_using') || !formData.get('mental_health_score') || 
            !formData.get('recovery_program')) {
            alert('Please fill all fields.');
            return;
        }

        loading.classList.remove('hidden');
        resultsSection.classList.add('hidden');

        try {
            const response = await fetch('', {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
                }
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }

            const result = await response.json();

            // Update Results
            document.getElementById('result-text').innerHTML = `
                <h3>🎯 Predicted Recovery Category: <strong>${result.predicted_class}</strong></h3>
                <p>Probability Distribution:</p>
                <ul>
                    <li>Short (0–6 months): <strong>${(result.prob_short * 100).toFixed(1)}%</strong></li>
                    <li>Medium (6–12 months): <strong>${(result.prob_medium * 100).toFixed(1)}%</strong></li>
                    <li>Long (12+ months): <strong>${(result.prob_long * 100).toFixed(1)}%</strong></li>
                </ul>
            `;

            // Animate Bars
            setTimeout(() => {
                document.getElementById('short-bar').style.width = `${result.prob_short * 100}%`;
                document.getElementById('medium-bar').style.width = `${result.prob_medium * 100}%`;
                document.getElementById('long-bar').style.width = `${result.prob_long * 100}%`;

                document.getElementById('short-prob').textContent = `${(result.prob_short * 100).toFixed(1)}%`;
                document.getElementById('medium-prob').textContent = `${(result.prob_medium * 100).toFixed(1)}%`;
                document.getElementById('long-prob').textContent = `${(result.prob_long * 100).toFixed(1)}%`;

                loading.classList.add('hidden');
                resultsSection.classList.remove('hidden');
                resultsSection.scrollIntoView({ behavior: 'smooth' });
            }, 1500);
        } catch (error) {
            console.error('Prediction error:', error);
            loading.classList.add('hidden');
            alert('Prediction failed. Please check your inputs and try again. (Error: ' + error.message + ')');
        }
    });
});