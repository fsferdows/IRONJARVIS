"""
Professional Website Template for JARVIS Fallback
==================================================
Generates a complete, multi-section professional website when the LLM
code generation fails or is unavailable. NOT a placeholder card — this
is a real website with nav, hero, stats, features, gallery, testimonials,
CTA, and footer with scroll animations and responsive design.
"""

import re
from datetime import datetime


def generate_professional_website(name: str, description: str) -> str:
    """Generate a complete professional website HTML string.
    
    Args:
        name: Project name (used for display and image queries)
        description: Full description of the website
    
    Returns:
        Complete HTML string ready to write to index.html
    """
    # Extract keywords for Unsplash images
    stopwords = {'a','an','the','for','to','with','that','can','will','app','create','build',
                 'make','generate','i','want','need','me','my','website','web','page','site',
                 'and','of','in','is','this','it','be','on','at','by','or','as'}
    words = re.findall(r'\w+', description.lower())
    keywords = [w for w in words if w not in stopwords and len(w) > 2][:5]
    img_query = ','.join(keywords[:3]) if keywords else 'business,modern'
    display_name = name.replace('_', ' ').replace('-', ' ').title()
    year = datetime.now().year
    short_desc = description[:120]
    
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="{short_desc}">
<title>{display_name}</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root {{
  --primary:#6366f1;--primary-dark:#4f46e5;--accent:#f59e0b;
  --bg-dark:#0f172a;--bg-card:#1e293b;--text-primary:#f1f5f9;--text-secondary:#94a3b8;
  --radius:16px;--shadow:0 20px 60px rgba(0,0,0,0.3);
}}
*{{margin:0;padding:0;box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{font-family:'Inter',sans-serif;background:var(--bg-dark);color:var(--text-primary);overflow-x:hidden}}

/* NAVBAR */
nav{{position:fixed;top:0;width:100%;z-index:1000;padding:16px 5%;display:flex;justify-content:space-between;align-items:center;background:rgba(15,23,42,0.8);backdrop-filter:blur(20px);border-bottom:1px solid rgba(255,255,255,0.05)}}
nav .logo{{font-size:1.5rem;font-weight:800;background:linear-gradient(135deg,var(--primary),var(--accent));-webkit-background-clip:text;-webkit-text-fill-color:transparent}}
nav ul{{list-style:none;display:flex;gap:32px}}
nav ul li a{{color:var(--text-secondary);text-decoration:none;font-weight:500;transition:color .3s}}
nav ul li a:hover{{color:var(--primary)}}
nav .cta-btn{{background:var(--primary);color:#fff;padding:10px 24px;border-radius:50px;text-decoration:none;font-weight:600;transition:all .3s}}
nav .cta-btn:hover{{background:var(--primary-dark);transform:translateY(-2px);box-shadow:0 8px 25px rgba(99,102,241,0.4)}}
.hamburger{{display:none;flex-direction:column;gap:5px;cursor:pointer;background:none;border:none;padding:5px}}
.hamburger span{{width:25px;height:2px;background:var(--text-primary);transition:all .3s;display:block}}

/* HERO */
.hero{{min-height:100vh;display:flex;align-items:center;padding:120px 5% 80px;position:relative;overflow:hidden}}
.hero::before{{content:'';position:absolute;top:-50%;right:-30%;width:800px;height:800px;background:radial-gradient(circle,rgba(99,102,241,0.15),transparent 70%);border-radius:50%}}
.hero-content{{max-width:600px;z-index:2}}
.hero-content .badge{{display:inline-block;background:rgba(99,102,241,0.15);color:var(--primary);padding:8px 20px;border-radius:50px;font-size:.85rem;font-weight:600;margin-bottom:24px;border:1px solid rgba(99,102,241,0.3)}}
.hero-content h1{{font-size:clamp(2.5rem,5vw,4rem);font-weight:800;line-height:1.1;margin-bottom:24px}}
.hero-content h1 em{{font-style:normal;background:linear-gradient(135deg,var(--primary),var(--accent));-webkit-background-clip:text;-webkit-text-fill-color:transparent}}
.hero-content p{{font-size:1.2rem;color:var(--text-secondary);line-height:1.7;margin-bottom:40px}}
.hero-buttons{{display:flex;gap:16px;flex-wrap:wrap}}
.btn-primary{{background:var(--primary);color:#fff;padding:14px 32px;border-radius:50px;text-decoration:none;font-weight:600;font-size:1rem;transition:all .3s;border:none;cursor:pointer;display:inline-block}}
.btn-primary:hover{{background:var(--primary-dark);transform:translateY(-3px);box-shadow:0 12px 35px rgba(99,102,241,0.4)}}
.btn-secondary{{background:transparent;color:var(--text-primary);padding:14px 32px;border-radius:50px;text-decoration:none;font-weight:600;border:1px solid rgba(255,255,255,0.2);transition:all .3s;cursor:pointer;display:inline-block}}
.btn-secondary:hover{{border-color:var(--primary);color:var(--primary)}}
.hero-image{{flex:1;display:flex;justify-content:center;z-index:2}}
.hero-image img{{width:100%;max-width:500px;border-radius:var(--radius);box-shadow:var(--shadow)}}

/* STATS */
.stats{{padding:80px 5%;display:grid;grid-template-columns:repeat(4,1fr);gap:32px;border-top:1px solid rgba(255,255,255,0.05);border-bottom:1px solid rgba(255,255,255,0.05)}}
.stat{{text-align:center}}
.stat .number{{font-size:2.5rem;font-weight:800;background:linear-gradient(135deg,var(--primary),var(--accent));-webkit-background-clip:text;-webkit-text-fill-color:transparent}}
.stat .label{{color:var(--text-secondary);font-size:.9rem;margin-top:8px}}

/* FEATURES */
.features{{padding:100px 5%}}
.section-header{{text-align:center;max-width:600px;margin:0 auto 64px}}
.section-header h2{{font-size:2.5rem;font-weight:800;margin-bottom:16px}}
.section-header p{{color:var(--text-secondary);font-size:1.1rem}}
.features-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:32px}}
.feature-card{{background:var(--bg-card);border:1px solid rgba(255,255,255,0.05);border-radius:var(--radius);padding:40px 32px;transition:all .4s cubic-bezier(.25,.46,.45,.94);position:relative;overflow:hidden}}
.feature-card::before{{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,var(--primary),var(--accent));transform:scaleX(0);transition:transform .4s}}
.feature-card:hover{{transform:translateY(-12px) scale(1.02);box-shadow:0 30px 60px rgba(0,0,0,0.4);border-color:rgba(99,102,241,0.3)}}
.feature-card:hover::before{{transform:scaleX(1)}}
.feature-card .icon{{font-size:2.5rem;margin-bottom:20px}}
.feature-card h3{{font-size:1.3rem;font-weight:700;margin-bottom:12px}}
.feature-card p{{color:var(--text-secondary);line-height:1.6}}

/* GALLERY */
.gallery{{padding:100px 5%;background:rgba(30,41,59,0.3)}}
.gallery-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}}
.gallery-item{{border-radius:var(--radius);overflow:hidden;aspect-ratio:4/3;position:relative;cursor:pointer}}
.gallery-item img{{width:100%;height:100%;object-fit:cover;transition:transform .5s}}
.gallery-item:hover img{{transform:scale(1.1)}}
.gallery-item::after{{content:'';position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,0.5),transparent);opacity:0;transition:opacity .3s}}
.gallery-item:hover::after{{opacity:1}}

/* TESTIMONIALS */
.testimonials{{padding:100px 5%}}
.testimonials-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:32px}}
.testimonial{{background:var(--bg-card);border:1px solid rgba(255,255,255,0.05);border-radius:var(--radius);padding:40px;transition:all .3s}}
.testimonial:hover{{transform:translateY(-8px);box-shadow:var(--shadow)}}
.testimonial .stars{{color:var(--accent);font-size:1.2rem;margin-bottom:16px}}
.testimonial blockquote{{color:var(--text-secondary);line-height:1.7;margin-bottom:24px;font-style:italic}}
.testimonial .author{{display:flex;align-items:center;gap:12px}}
.testimonial .avatar{{width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,var(--primary),var(--accent));display:flex;align-items:center;justify-content:center;font-weight:700;font-size:1.2rem;flex-shrink:0}}
.testimonial .name{{font-weight:600}}
.testimonial .role{{font-size:.85rem;color:var(--text-secondary)}}

/* CTA */
.cta-section{{padding:100px 5%;text-align:center;background:linear-gradient(135deg,rgba(99,102,241,0.1),rgba(245,158,11,0.05));border-top:1px solid rgba(255,255,255,0.05)}}
.cta-section h2{{font-size:2.5rem;font-weight:800;margin-bottom:16px}}
.cta-section p{{color:var(--text-secondary);font-size:1.1rem;max-width:500px;margin:0 auto 40px}}

/* FOOTER */
footer{{padding:64px 5% 32px;border-top:1px solid rgba(255,255,255,0.05)}}
.footer-grid{{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:48px;margin-bottom:48px}}
.footer-brand .logo{{font-size:1.3rem;font-weight:800;background:linear-gradient(135deg,var(--primary),var(--accent));-webkit-background-clip:text;-webkit-text-fill-color:transparent}}
.footer-brand p{{color:var(--text-secondary);margin-top:12px;line-height:1.6}}
footer h4{{font-weight:600;margin-bottom:16px}}
footer ul{{list-style:none}}
footer ul li{{margin-bottom:10px}}
footer ul li a{{color:var(--text-secondary);text-decoration:none;transition:color .3s}}
footer ul li a:hover{{color:var(--primary)}}
.footer-bottom{{text-align:center;padding-top:32px;border-top:1px solid rgba(255,255,255,0.05);color:var(--text-secondary);font-size:.85rem}}

/* ANIMATIONS */
.fade-in{{opacity:0;transform:translateY(30px);transition:all .6s ease-out}}
.fade-in.visible{{opacity:1;transform:translateY(0)}}

/* RESPONSIVE */
@media(max-width:768px){{
  nav ul{{display:none}}
  .hamburger{{display:flex}}
  nav ul.active{{display:flex;flex-direction:column;position:absolute;top:100%;left:0;right:0;background:rgba(15,23,42,0.95);padding:20px;gap:16px}}
  .hero{{flex-direction:column;text-align:center;padding-top:100px}}
  .hero-content{{max-width:100%}}
  .hero-buttons{{justify-content:center}}
  .hero-image{{margin-top:40px}}
  .stats{{grid-template-columns:repeat(2,1fr)}}
  .features-grid,.gallery-grid,.testimonials-grid{{grid-template-columns:1fr}}
  .footer-grid{{grid-template-columns:1fr}}
}}
</style>
</head>
<body>

<nav>
  <div class="logo">{display_name}</div>
  <ul id="navLinks">
    <li><a href="#features">Features</a></li>
    <li><a href="#gallery">Gallery</a></li>
    <li><a href="#testimonials">Reviews</a></li>
    <li><a href="#contact">Contact</a></li>
  </ul>
  <a href="#contact" class="cta-btn">Get Started</a>
  <button class="hamburger" onclick="document.getElementById('navLinks').classList.toggle('active')" aria-label="Menu">
    <span></span><span></span><span></span>
  </button>
</nav>

<section class="hero">
  <div class="hero-content">
    <div class="badge">Welcome to {display_name}</div>
    <h1>Exceptional <em>Quality</em> &amp; Service You Deserve</h1>
    <p>{description}. We are committed to delivering excellence with modern solutions tailored to your needs.</p>
    <div class="hero-buttons">
      <a href="#contact" class="btn-primary">Get Started Today</a>
      <a href="#features" class="btn-secondary">Learn More</a>
    </div>
  </div>
  <div class="hero-image">
    <img src="https://source.unsplash.com/random/600x500/?{img_query}" alt="{display_name}" loading="lazy">
  </div>
</section>

<section class="stats">
  <div class="stat fade-in"><div class="number" data-target="500">0</div><div class="label">Happy Clients</div></div>
  <div class="stat fade-in"><div class="number" data-target="150">0</div><div class="label">Projects Done</div></div>
  <div class="stat fade-in"><div class="number" data-target="10">0</div><div class="label">Years Experience</div></div>
  <div class="stat fade-in"><div class="number" data-target="24">0</div><div class="label">Support Hours</div></div>
</section>

<section class="features" id="features">
  <div class="section-header fade-in">
    <h2>Why Choose Us</h2>
    <p>We combine expertise with modern technology to deliver outstanding results every time.</p>
  </div>
  <div class="features-grid">
    <div class="feature-card fade-in"><div class="icon">&#127919;</div><h3>Premium Quality</h3><p>Every detail crafted with precision and care to exceed expectations and deliver lasting value.</p></div>
    <div class="feature-card fade-in"><div class="icon">&#9889;</div><h3>Fast &amp; Reliable</h3><p>We deliver on time, every time. Our streamlined process ensures efficiency without compromise.</p></div>
    <div class="feature-card fade-in"><div class="icon">&#128737;</div><h3>Trusted &amp; Secure</h3><p>Your satisfaction and security are our top priority with the highest standards of professionalism.</p></div>
    <div class="feature-card fade-in"><div class="icon">&#127912;</div><h3>Modern Design</h3><p>Contemporary aesthetics combined with functionality create an experience that stands out.</p></div>
    <div class="feature-card fade-in"><div class="icon">&#129309;</div><h3>Expert Support</h3><p>Our dedicated team is available around the clock to ensure everything runs smoothly for you.</p></div>
    <div class="feature-card fade-in"><div class="icon">&#128142;</div><h3>Best Value</h3><p>Competitive pricing with unmatched quality. Everyone deserves access to excellence.</p></div>
  </div>
</section>

<section class="gallery" id="gallery">
  <div class="section-header fade-in">
    <h2>Our Showcase</h2>
    <p>Take a look at some of our finest work and see the quality for yourself.</p>
  </div>
  <div class="gallery-grid">
    <div class="gallery-item fade-in"><img src="https://source.unsplash.com/random/600x450/?{img_query},professional" alt="Showcase 1" loading="lazy"></div>
    <div class="gallery-item fade-in"><img src="https://source.unsplash.com/random/600x450/?{img_query},modern" alt="Showcase 2" loading="lazy"></div>
    <div class="gallery-item fade-in"><img src="https://source.unsplash.com/random/600x450/?{img_query},luxury" alt="Showcase 3" loading="lazy"></div>
    <div class="gallery-item fade-in"><img src="https://source.unsplash.com/random/600x450/?{img_query},design" alt="Showcase 4" loading="lazy"></div>
    <div class="gallery-item fade-in"><img src="https://source.unsplash.com/random/600x450/?{img_query},elegant" alt="Showcase 5" loading="lazy"></div>
    <div class="gallery-item fade-in"><img src="https://source.unsplash.com/random/600x450/?{img_query},quality" alt="Showcase 6" loading="lazy"></div>
  </div>
</section>

<section class="testimonials" id="testimonials">
  <div class="section-header fade-in">
    <h2>What Our Clients Say</h2>
    <p>Real experiences from people who trust us with their needs.</p>
  </div>
  <div class="testimonials-grid">
    <div class="testimonial fade-in">
      <div class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
      <blockquote>Absolutely exceptional experience from start to finish. The quality exceeded my expectations and the team was incredibly professional.</blockquote>
      <div class="author"><div class="avatar">S</div><div><div class="name">Sarah Johnson</div><div class="role">Business Owner</div></div></div>
    </div>
    <div class="testimonial fade-in">
      <div class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
      <blockquote>I have tried many services before, but nothing compares. The attention to detail and customer care is simply outstanding.</blockquote>
      <div class="author"><div class="avatar">M</div><div><div class="name">Michael Chen</div><div class="role">Creative Director</div></div></div>
    </div>
    <div class="testimonial fade-in">
      <div class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
      <blockquote>From the first consultation to final delivery, everything was seamless. I highly recommend their services to anyone.</blockquote>
      <div class="author"><div class="avatar">E</div><div><div class="name">Emily Rodriguez</div><div class="role">Marketing Manager</div></div></div>
    </div>
  </div>
</section>

<section class="cta-section" id="contact">
  <div class="fade-in">
    <h2>Ready to Get Started?</h2>
    <p>Join hundreds of satisfied clients and experience the difference today.</p>
    <a href="mailto:hello@example.com" class="btn-primary">Contact Us Now</a>
  </div>
</section>

<footer>
  <div class="footer-grid">
    <div class="footer-brand">
      <div class="logo">{display_name}</div>
      <p>{short_desc}</p>
    </div>
    <div>
      <h4>Quick Links</h4>
      <ul><li><a href="#features">Features</a></li><li><a href="#gallery">Gallery</a></li><li><a href="#testimonials">Reviews</a></li><li><a href="#contact">Contact</a></li></ul>
    </div>
    <div>
      <h4>Services</h4>
      <ul><li><a href="#">Consulting</a></li><li><a href="#">Design</a></li><li><a href="#">Development</a></li><li><a href="#">Support</a></li></ul>
    </div>
    <div>
      <h4>Contact</h4>
      <ul><li><a href="mailto:hello@example.com">hello@example.com</a></li><li><a href="tel:+1234567890">+1 (234) 567-890</a></li></ul>
    </div>
  </div>
  <div class="footer-bottom">&copy; {year} {display_name}. All rights reserved.</div>
</footer>

<script>
// Scroll-triggered fade-in animations
const observer = new IntersectionObserver(function(entries) {{
  entries.forEach(function(e) {{ if(e.isIntersecting) e.target.classList.add('visible'); }});
}}, {{ threshold: 0.1 }});
document.querySelectorAll('.fade-in').forEach(function(el) {{ observer.observe(el); }});

// Counter animation for stats
document.querySelectorAll('.number[data-target]').forEach(function(el) {{
  var target = parseInt(el.dataset.target);
  var obs = new IntersectionObserver(function(entries) {{
    if(entries[0].isIntersecting) {{
      var current = 0;
      var step = Math.ceil(target / 60);
      var timer = setInterval(function() {{
        current += step;
        if(current >= target) {{ current = target; clearInterval(timer); }}
        el.textContent = current + '+';
      }}, 30);
      obs.disconnect();
    }}
  }});
  obs.observe(el);
}});

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach(function(a) {{
  a.addEventListener('click', function(e) {{
    e.preventDefault();
    var target = document.querySelector(a.getAttribute('href'));
    if(target) target.scrollIntoView({{ behavior: 'smooth' }});
    document.getElementById('navLinks').classList.remove('active');
  }});
}});
</script>
</body>
</html>'''
