// JS logger — level controlled by Flask DEBUG flag
// DEBUG is injected by Jinja2 from settings.json via Flask

const logger = (() => {
    const DEBUG = window.__DEBUG__ || false;

    return {
        debug: (...args) => DEBUG && console.debug("[DEBUG]", ...args),
        info:  (...args) => console.info("[INFO]", ...args),
        warn:  (...args) => console.warn("[WARN]", ...args),
        error: (...args) => console.error("[ERROR]", ...args),
    };
})();

// Ambient ripple canvas — shared across all pages
function initAmbientCanvas(canvasId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    let W, H, drops = [];

    function resize() {
        W = canvas.width  = window.innerWidth;
        H = canvas.height = window.innerHeight;
    }
    resize();
    window.addEventListener("resize", resize);

    class Drop {
        constructor(x, y) {
            this.x     = x ?? Math.random() * W;
            this.y     = y ?? Math.random() * H;
            this.r     = 0;
            this.maxR  = 55 + Math.random() * 100;
            this.speed = 0.3 + Math.random() * 0.45;
            this.alpha = 0.14 + Math.random() * 0.16;
            this.hue   = Math.random() > .5 ? "122,158,142" : "201,169,122";
        }
        update() { this.r += this.speed; }
        draw() {
            const a = this.alpha * (1 - this.r / this.maxR);
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.r, 0, Math.PI * 2);
            ctx.strokeStyle = `rgba(${this.hue},${a})`;
            ctx.lineWidth = 1.1;
            ctx.stroke();
        }
        done() { return this.r >= this.maxR; }
    }

    for (let i = 0; i < 5; i++) drops.push(new Drop());
    setInterval(() => { if (drops.length < 18) drops.push(new Drop()); }, 2000);

    canvas.addEventListener("click", e => {
        drops.push(new Drop(e.clientX, e.clientY));
        logger.debug(`Ripple created at x:${e.clientX} y:${e.clientY}`);
    });

    function loop() {
        ctx.clearRect(0, 0, W, H);
        drops = drops.filter(d => !d.done());
        drops.forEach(d => { d.update(); d.draw(); });
        requestAnimationFrame(loop);
    }
    loop();
    logger.info("Ambient canvas initialized");
}
