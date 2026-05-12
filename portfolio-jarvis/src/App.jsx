import { useEffect, useRef, useState } from 'react'
import { motion, useScroll, useSpring, useTransform, AnimatePresence } from 'framer-motion'
import { 
  Mail, 
  ArrowUpRight, 
  ArrowDown,
  Code2, 
  Cpu, 
  Layers, 
  Smartphone, 
  Send,
  Briefcase,
  ExternalLink,
  ChevronRight,
  Monitor,
  Database,
  FastForward,
  CheckCircle2
} from 'lucide-react'
import Lenis from '@studio-freight/lenis'

const Github = (props) => (
  <svg {...props} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.28 1.15-.28 2.35 0 3.5-.73 1.02-1.08 2.25-1 3.5 0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/></svg>
)

const Twitter = (props) => (
  <svg {...props} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M22 4s-.7 2.1-2 3.4c1.6 10-9.4 17.3-18 11.6 2.2.1 4.4-.6 6-2C3 15.5.5 9.6 3 5c2.2 2.6 5.6 4.1 9 4-.9-4.2 4-6.6 7-3.8 1.1 0 3-1.2 3-1.2z"/></svg>
)

const Linkedin = (props) => (
  <svg {...props} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/></svg>
)

// --- Components ---

const MagneticWrapper = ({ children, strength = 0.5 }) => {
  const ref = useRef(null)
  const [position, setPosition] = useState({ x: 0, y: 0 })

  const handleMouseMove = (e) => {
    const { clientX, clientY } = e
    const { left, top, width, height } = ref.current.getBoundingClientRect()
    const x = (clientX - (left + width / 2)) * strength
    const y = (clientY - (top + height / 2)) * strength
    setPosition({ x, y })
  }

  const handleMouseLeave = () => {
    setPosition({ x: 0, y: 0 })
  }

  return (
    <motion.div
      ref={ref}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      animate={{ x: position.x, y: position.y }}
      transition={{ type: "spring", stiffness: 150, damping: 15, mass: 0.1 }}
    >
      {children}
    </motion.div>
  )
}

const Navbar = () => {
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 50)
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  return (
    <motion.nav 
      initial={{ y: -100, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-500 px-6 py-8 ${
        scrolled ? 'py-4 bg-background/80 backdrop-blur-md border-b border-white/5' : 'bg-transparent'
      }`}
    >
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <div className="text-2xl font-black tracking-tighter text-white font-heading">
          JARVIS<span className="text-accent">.</span>
        </div>
        
        <div className="hidden md:flex items-center gap-10">
          {['Projects', 'Skills', 'About', 'Contact'].map((item) => (
            <a 
              key={item} 
              href={`#${item.toLowerCase()}`}
              className="text-sm font-medium text-premium-silver hover:text-white transition-colors relative group"
            >
              {item}
              <span className="absolute -bottom-1 left-0 w-0 h-[1px] bg-accent transition-all group-hover:w-full" />
            </a>
          ))}
        </div>

        <MagneticWrapper strength={0.3}>
          <button className="bg-white text-background px-6 py-2 rounded-full font-bold text-sm hover:scale-105 transition-transform active:scale-95 cursor-pointer">
            Let's Talk
          </button>
        </MagneticWrapper>
      </div>
    </motion.nav>
  )
}

const Hero = () => {
  const containerRef = useRef(null)
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start start", "end start"]
  })

  const y = useTransform(scrollYProgress, [0, 1], ["0%", "50%"])
  const opacity = useTransform(scrollYProgress, [0, 0.8], [1, 0])
  const scale = useTransform(scrollYProgress, [0, 1], [1, 0.9])

  return (
    <section ref={containerRef} className="h-screen flex items-center justify-center relative overflow-hidden bg-mesh bg-dot-grid">
      <motion.div 
        style={{ y, opacity, scale }}
        className="text-center z-10 px-6"
      >
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="mb-6"
        >
          <span className="px-4 py-1.5 rounded-full border border-white/10 text-accent text-xs font-bold tracking-widest uppercase bg-white/5 inline-block">
            Available for New Projects
          </span>
        </motion.div>

        <motion.h1 
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 1, ease: [0.16, 1, 0.3, 1] }}
          className="text-7xl md:text-[10rem] font-black font-heading leading-[0.8] tracking-tighter mb-8"
        >
          CRAFTING<br />
          <span className="text-gradient">DIGITAL</span><br />
          FUTURE
        </motion.h1>

        <motion.p 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4, duration: 0.8 }}
          className="text-xl md:text-2xl text-premium-silver max-w-2xl mx-auto mb-10 font-light"
        >
          Senior Fullstack Developer specializing in AI-driven experiences and high-fidelity interfaces.
        </motion.p>

        <div className="flex flex-col md:flex-row gap-6 justify-center items-center">
          <MagneticWrapper>
            <button className="bg-accent text-background px-10 py-5 rounded-full font-black text-lg hover:shadow-[0_0_40px_rgba(34,197,94,0.3)] transition-all cursor-pointer flex items-center gap-2 group">
              View Work <ArrowUpRight className="group-hover:translate-x-1 group-hover:-translate-y-1 transition-transform" />
            </button>
          </MagneticWrapper>
          
          <div className="flex gap-6">
            {[Github, Twitter, Linkedin].map((Icon, i) => (
              <MagneticWrapper key={i}>
                <div className="w-12 h-12 rounded-full border border-white/10 flex items-center justify-center hover:bg-white/5 cursor-pointer transition-colors">
                  <Icon className="w-5 h-5 text-premium-silver hover:text-white" />
                </div>
              </MagneticWrapper>
            ))}
          </div>
        </div>
      </motion.div>

      <motion.div 
        animate={{ y: [0, 10, 0] }}
        transition={{ duration: 2, repeat: Infinity }}
        className="absolute bottom-10 left-1/2 -translate-x-1/2 flex flex-col items-center gap-2 opacity-30"
      >
        <span className="text-[10px] uppercase tracking-[0.3em] font-bold">Scroll</span>
        <ArrowDown className="w-4 h-4" />
      </motion.div>
    </section>
  )
}

const ProjectCard = ({ project, index }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 50 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ duration: 0.8, delay: index * 0.1 }}
      className="group relative aspect-[16/10] overflow-hidden rounded-[2.5rem] bg-secondary/30 border border-white/5"
    >
      <div className="absolute inset-0 bg-gradient-to-t from-background/90 via-background/20 to-transparent z-10 opacity-60 group-hover:opacity-40 transition-opacity" />
      <img 
        src={project.image} 
        alt={project.title} 
        className="w-full h-full object-cover grayscale group-hover:grayscale-0 transition-all duration-1000 group-hover:scale-110"
      />
      
      <div className="absolute bottom-10 left-10 right-10 z-20 flex justify-between items-end">
        <div>
          <div className="flex gap-2 mb-3">
            {project.tags.map(tag => (
              <span key={tag} className="text-[10px] uppercase tracking-wider font-bold text-accent bg-accent/10 px-2 py-0.5 rounded-full">
                {tag}
              </span>
            ))}
          </div>
          <h3 className="text-4xl font-bold font-heading mb-2">{project.title}</h3>
          <p className="text-premium-silver text-sm opacity-0 group-hover:opacity-100 transition-opacity duration-500 max-w-sm">
            {project.description}
          </p>
        </div>
        
        <MagneticWrapper strength={0.2}>
          <div className="w-16 h-16 rounded-full glass flex items-center justify-center border border-white/10 hover:bg-accent hover:text-background transition-all group/btn">
            <ArrowUpRight className="w-8 h-8 group-hover/btn:translate-x-1 group-hover/btn:-translate-y-1 transition-transform" />
          </div>
        </MagneticWrapper>
      </div>
    </motion.div>
  )
}

const Projects = () => {
  const projects = [
    { 
      title: "Nova Intelligence", 
      tags: ["AI", "React", "Python"], 
      description: "Advanced data visualization dashboard for neural networks.",
      image: "https://images.unsplash.com/photo-1639322537228-f710d846310a?auto=format&fit=crop&q=80&w=1200" 
    },
    { 
      title: "Elysium Real Estate", 
      tags: ["WebGL", "Three.js"], 
      description: "Hyper-realistic 3D walkthroughs for luxury properties.",
      image: "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?auto=format&fit=crop&q=80&w=1200" 
    },
    { 
      title: "Zenith Pay", 
      tags: ["Fintech", "Mobile"], 
      description: "Secure and instantaneous cross-border payment gateway.",
      image: "https://images.unsplash.com/photo-1642104704074-907c0698bcd9?auto=format&fit=crop&q=80&w=1200" 
    },
    { 
      title: "Orbit Social", 
      tags: ["Next.js", "Socket.io"], 
      description: "Real-time communication platform for creative teams.",
      image: "https://images.unsplash.com/photo-1614850523296-d8c1af93d400?auto=format&fit=crop&q=80&w=1200" 
    }
  ]

  return (
    <section id="projects" className="py-40 px-6 max-w-7xl mx-auto">
      <div className="flex flex-col md:flex-row justify-between items-end mb-20 gap-8">
        <div className="max-w-2xl">
          <h2 className="text-accent text-sm font-bold uppercase tracking-[0.5em] mb-4">Selected Work</h2>
          <h1 className="text-6xl md:text-8xl font-black font-heading leading-tight italic">CASE STUDIES</h1>
        </div>
        <p className="text-premium-silver text-lg max-w-xs font-light">
          A collection of projects where design meets industrial-grade engineering.
        </p>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
        {projects.map((p, i) => (
          <ProjectCard key={i} project={p} index={i} />
        ))}
      </div>
    </section>
  )
}

const Skills = () => {
  const skills = [
    { name: "Frontend Architecture", level: "Expert", icon: <Monitor /> },
    { name: "Backend Engineering", level: "Senior", icon: <Database /> },
    { name: "AI/ML Integration", level: "Advanced", icon: <Cpu /> },
    { name: "UI/UX Design", level: "Artistic", icon: <Layers /> },
    { name: "Performance SEO", level: "Expert", icon: <FastForward /> },
    { name: "Scalable Systems", level: "Senior", icon: <CheckCircle2 /> }
  ]

  return (
    <section id="skills" className="py-40 bg-accent/5 backdrop-blur-3xl relative">
      <div className="max-w-7xl mx-auto px-6">
        <div className="text-center mb-24">
          <h2 className="text-accent text-sm font-bold uppercase tracking-[0.5em] mb-4">Mastery</h2>
          <h1 className="text-6xl md:text-8xl font-black font-heading">CAPABILITIES</h1>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {skills.map((skill, i) => (
            <motion.div 
              key={i}
              initial={{ opacity: 0, scale: 0.9 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: i * 0.1 }}
              className="p-10 rounded-[2rem] glass border border-white/5 hover:border-accent/30 transition-all group cursor-pointer"
            >
              <div className="bg-white/5 p-4 rounded-2xl w-fit text-accent mb-8 group-hover:scale-110 transition-transform">
                {skill.icon}
              </div>
              <h3 className="text-2xl font-bold mb-2">{skill.name}</h3>
              <div className="flex items-center gap-2">
                <div className="h-1 flex-1 bg-white/10 rounded-full overflow-hidden">
                  <motion.div 
                    initial={{ width: 0 }}
                    whileInView={{ width: '100%' }}
                    transition={{ duration: 1.5, delay: 0.5 }}
                    className="h-full bg-accent"
                  />
                </div>
                <span className="text-[10px] font-black text-premium-silver uppercase">{skill.level}</span>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}

const Contact = () => {
  return (
    <section id="contact" className="py-40 px-6 max-w-5xl mx-auto text-center">
      <motion.div 
        initial={{ opacity: 0, scale: 0.8 }}
        whileInView={{ opacity: 1, scale: 1 }}
        transition={{ duration: 1 }}
        className="space-y-6 mb-20"
      >
        <h2 className="text-accent text-sm font-bold uppercase tracking-[0.5em]">Collaboration</h2>
        <h1 className="text-7xl md:text-[9rem] font-black font-heading leading-none tracking-tighter">
          HAVE AN<br />
          <span className="text-gradient">IDEA?</span>
        </h1>
      </motion.div>
      
      <div className="flex flex-col md:flex-row gap-12 items-center justify-center">
        <MagneticWrapper strength={0.2}>
          <a href="mailto:hello@jarvis.ai" className="text-3xl md:text-5xl font-heading font-medium hover:text-accent transition-colors underline decoration-1 underline-offset-8">
            hello@jarvis.ai
          </a>
        </MagneticWrapper>
        
        <div className="h-px w-20 bg-white/10 hidden md:block" />
        
        <div className="flex gap-8">
          <MagneticWrapper><Github className="w-8 h-8 opacity-50 hover:opacity-100 transition-opacity cursor-pointer" /></MagneticWrapper>
          <MagneticWrapper><Linkedin className="w-8 h-8 opacity-50 hover:opacity-100 transition-opacity cursor-pointer" /></MagneticWrapper>
          <MagneticWrapper><Twitter className="w-8 h-8 opacity-50 hover:opacity-100 transition-opacity cursor-pointer" /></MagneticWrapper>
        </div>
      </div>
    </section>
  )
}

const Footer = () => {
  return (
    <footer className="py-20 border-t border-white/5 px-6">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between items-center gap-10">
        <div className="text-4xl font-black tracking-tighter font-heading italic">JARVIS</div>
        
        <div className="flex flex-wrap justify-center gap-10 text-[10px] font-black uppercase tracking-widest text-premium-silver">
          {['Instagram', 'Dribbble', 'Behance', 'Github', 'Twitter'].map(link => (
            <a key={link} href="#" className="hover:text-accent transition-colors">{link}</a>
          ))}
        </div>
        
        <div className="text-right text-[10px] font-bold text-premium-silver/30">
          DESIGNED BY ANTIGRAVITY<br />
          © 2026 JARVIS PORTFOLIO
        </div>
      </div>
    </footer>
  )
}

function App() {
  const { scrollYProgress } = useScroll()
  const scaleX = useSpring(scrollYProgress, {
    stiffness: 100,
    damping: 30,
    restDelta: 0.001
  })

  useEffect(() => {
    const lenis = new Lenis({
      duration: 1.2,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
    })

    function raf(time) {
      lenis.raf(time)
      requestAnimationFrame(raf)
    }

    requestAnimationFrame(raf)

    return () => {
      lenis.destroy()
    }
  }, [])

  return (
    <main className="bg-background text-white selection:bg-accent selection:text-background relative">
      <div className="noise" />
      <motion.div 
        className="fixed top-0 left-0 right-0 h-[2px] bg-accent z-[100] origin-left" 
        style={{ scaleX }} 
      />
      <Navbar />
      <Hero />
      <Projects />
      <Skills />
      <Contact />
      <Footer />
    </main>
  )
}

export default App
