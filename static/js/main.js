document.addEventListener("DOMContentLoaded", () => {
    console.log("Core UI Engine Operational Initialization Completed.");
    
    // Global Form Button Ripple Effect Engine
    const premiumButtons = document.querySelectorAll('.btn-premium');
    premiumButtons.forEach(button => {
        button.addEventListener('click', function (e) {
            let x = e.clientX - e.target.getBoundingClientRect().left;
            let y = e.clientY - e.target.getBoundingClientRect().top;
            let ripple = document.createElement('span');
            ripple.style.left = x + 'px';
            ripple.style.top = y + 'px';
            ripple.classList.add('ripple-effect');
            this.appendChild(ripple);
            setTimeout(() => { ripple.remove(); }, 600);
        });
    });
});