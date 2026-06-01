// Run immediately to prevent FOUC (Flash of Unstyled Content)
if (localStorage.getItem('theme') === 'dark') {
    document.documentElement.classList.add('dark-theme');
}

document.addEventListener("DOMContentLoaded", function() {
    // Live Clock Update
    function updateClock() {
        const clockElement = document.getElementById('live-clock');
        if (clockElement) {
            const now = new Date();
            const timeStr = now.toLocaleTimeString('en-US', { 
                hour: '2-digit', 
                minute: '2-digit', 
                second: '2-digit', 
                hour12: true 
            }); 
            clockElement.textContent = timeStr;
        }
    }
    setInterval(updateClock, 1000);
    updateClock(); // Initial call

    // --- Modern Page Staggering ---
    function initStaggering() {
        const items = document.querySelectorAll('.card, .bill-card, .stat-card, .home-btn, .audit-section, .no-records, .history-controls, .login-card');
        items.forEach((el, index) => {
            el.classList.add('stagger-item');
            setTimeout(() => {
                el.classList.add('visible');
            }, 80 * (index + 1));
        });
    }

    // Refined Loader Exit
    const loader = document.getElementById('loader');
    if (loader) {
        setTimeout(() => {
            loader.style.opacity = '0';
            loader.style.transform = 'scale(1.1)';
            loader.style.transition = 'all 0.8s cubic-bezier(0.4, 0, 0.2, 1)';
            setTimeout(() => {
                loader.style.display = 'none';
                initStaggering(); // Start reveal after loader is gone
            }, 800);
        }, 1500);
    } else {
        initStaggering();
    }

    // Create Custom Celestial Toggle
    const toggleContainer = document.createElement("button");
    toggleContainer.className = "theme-toggle-btn";
    toggleContainer.setAttribute("aria-label", "Toggle Dark Mode");
    
    const stage = document.createElement("div");
    stage.className = "celestial-stage";
    
    const sun = document.createElement("span");
    sun.className = "sun-icon";
    sun.innerHTML = "☀️";
    
    const moon = document.createElement("span");
    moon.className = "moon-icon";
    moon.innerHTML = "🌙";
    
    stage.appendChild(sun);
    stage.appendChild(moon);
    toggleContainer.appendChild(stage);
    document.body.appendChild(toggleContainer);

    toggleContainer.onclick = function(e) {
        // Fallback for browsers that don't support View Transition API
        if (!document.startViewTransition) {
            const currentlyDark = document.documentElement.classList.toggle('dark-theme');
            localStorage.setItem('theme', currentlyDark ? 'dark' : 'light');
            
            // Temporary pop animation fallback
            toggleContainer.style.transform = "scale(0.8) rotate(15deg)";
            setTimeout(() => { toggleContainer.style.transform = ""; }, 400);
            return;
        }

        document.startViewTransition(() => {
            const currentlyDark = document.documentElement.classList.toggle('dark-theme');
            localStorage.setItem('theme', currentlyDark ? 'dark' : 'light');
        });
    };

    // Magnetic Button Effect (Subdued version) - Global Observer
    document.addEventListener('mousemove', function(e) {
        const magneticElements = document.querySelectorAll('.home-btn, .btn-primary, .btn-logout, .stat-card, .btn-secondary, .theme-toggle-btn');
        magneticElements.forEach(el => {
            const rect = el.getBoundingClientRect();
            const x = e.clientX - rect.left - rect.width / 2;
            const y = e.clientY - rect.top - rect.height / 2;
            
            if (Math.abs(x) < 70 && Math.abs(y) < 70) {
                const strength = el.classList.contains('theme-toggle-btn') ? 0.2 : 0.04;
                el.style.transform = `translate(${x * strength}px, ${y * strength}px) ${el.matches(':hover') ? 'scale(1.05)' : ''}`;
                el.style.transition = "transform 0.1s ease-out";
            } else {
                if (!el.matches(':hover')) {
                    el.style.transform = '';
                    el.style.transition = "transform 0.6s cubic-bezier(0.2, 0.8, 0.2, 1)";
                }
            }
        });
    });
});
