from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Pt
import copy

# ── Color Palette (Cyber Aurora Theme) ──
BG_DARK       = RGBColor(0x0D, 0x0D, 0x1A)   # Deep dark navy
BG_CARD       = RGBColor(0x1A, 0x1A, 0x2E)   # Card background
CYBER_PINK    = RGBColor(0xE6, 0x39, 0x46)   # Accent pink/red
NEON_MINT     = RGBColor(0x2D, 0xC6, 0x53)   # Accent mint/green
ELECTRIC_IND  = RGBColor(0x7B, 0x2F, 0xFF)   # Electric indigo
ACCENT_BLUE   = RGBColor(0x00, 0xB4, 0xD8)   # Accent cyan-blue
WHITE         = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY    = RGBColor(0xC8, 0xC8, 0xD8)
MID_GRAY      = RGBColor(0x88, 0x88, 0xAA)
GOLD          = RGBColor(0xFF, 0xD6, 0x00)
ORANGE        = RGBColor(0xFF, 0x8C, 0x00)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

W = prs.slide_width
H = prs.slide_height

# ══════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════════════

def blank_slide():
    layout = prs.slide_layouts[6]  # Completely blank
    return prs.slides.add_slide(layout)

def fill_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_rect(slide, x, y, w, h, color, alpha=None):
    shape = slide.shapes.add_shape(1, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def add_text(slide, text, x, y, w, h,
             font_size=18, bold=False, color=WHITE,
             align=PP_ALIGN.LEFT, italic=False, wrap=True):
    txBox = slide.shapes.add_textbox(x, y, w, h)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.italic = italic
    return txBox

def add_multiline(slide, lines, x, y, w, h,
                  font_size=14, color=WHITE, line_spacing=None):
    """lines: list of (text, bold, color_override)"""
    txBox = slide.shapes.add_textbox(x, y, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    first = True
    for (text, bold, col) in lines:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = text
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = col if col else color
    return txBox

def add_divider(slide, y, color=CYBER_PINK, thickness=3):
    add_rect(slide, Inches(0.5), y, W - Inches(1), Pt(thickness), color)

def add_badge(slide, text, x, y, bg_color, text_color=WHITE, font_size=10):
    w = Inches(1.6)
    h = Inches(0.32)
    shape = slide.shapes.add_shape(9, x, y, w, h)  # Rounded rectangle
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.fill.background()
    tf = shape.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = True
    run.font.color.rgb = text_color
    return shape

def slide_header(slide, title, subtitle=None, accent=CYBER_PINK):
    # Top accent bar
    add_rect(slide, 0, 0, W, Inches(0.08), accent)
    # Title
    add_text(slide, title,
             Inches(0.6), Inches(0.2), W - Inches(1.2), Inches(0.7),
             font_size=32, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    if subtitle:
        add_text(slide, subtitle,
                 Inches(0.6), Inches(0.85), W - Inches(1.2), Inches(0.4),
                 font_size=14, bold=False, color=LIGHT_GRAY, align=PP_ALIGN.LEFT)
    # Slide number divider
    add_divider(slide, Inches(1.25), color=accent, thickness=2)

def info_card(slide, x, y, w, h, title, body_lines, accent=NEON_MINT, icon_char="▶"):
    """Draw a glassmorphic info card"""
    card = slide.shapes.add_shape(9, x, y, w, h)
    card.fill.solid()
    card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent
    card.line.width = Pt(1.2)

    # Title bar at top
    title_bar = slide.shapes.add_shape(1, x, y, w, Inches(0.38))
    title_bar.fill.solid()
    title_bar.fill.fore_color.rgb = accent
    title_bar.fill.fore_color.theme_color  # just to be safe
    title_bar.line.fill.background()

    add_text(slide, f"  {icon_char}  {title}",
             x + Inches(0.05), y + Inches(0.02), w - Inches(0.1), Inches(0.34),
             font_size=11, bold=True, color=BG_DARK, align=PP_ALIGN.LEFT)

    # Body
    lines = [(l, False, LIGHT_GRAY) for l in body_lines]
    add_multiline(slide, lines,
                  x + Inches(0.12), y + Inches(0.42),
                  w - Inches(0.24), h - Inches(0.5),
                  font_size=10, color=LIGHT_GRAY)

def code_box(slide, code_text, x, y, w, h, lang="JS"):
    box = slide.shapes.add_shape(9, x, y, w, h)
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x0A, 0x0A, 0x16)
    box.line.color.rgb = RGBColor(0x33, 0x33, 0x55)
    box.line.width = Pt(1)

    # Lang badge top-right
    add_badge(slide, lang, x + w - Inches(0.9), y + Inches(0.05),
              ELECTRIC_IND, WHITE, 8)

    txBox = slide.shapes.add_textbox(
        x + Inches(0.12), y + Inches(0.1),
        w - Inches(0.24), h - Inches(0.2))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.add_run()
    run.text = code_text
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0xA8, 0xFF, 0x78)  # green terminal
    run.font.name = "Courier New"


# ══════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE SLIDE
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)

# Background gradient feel — stacked rectangles
add_rect(slide, 0, 0, W, H, RGBColor(0x0D, 0x0D, 0x1A))
add_rect(slide, W - Inches(5), 0, Inches(5), H, RGBColor(0x12, 0x12, 0x28))

# Decorative corner accent
add_rect(slide, 0, 0, Inches(0.12), H, CYBER_PINK)
add_rect(slide, 0, H - Inches(0.12), W, Inches(0.12), ELECTRIC_IND)

# Glowing orb effect
add_rect(slide, W - Inches(4.5), Inches(0.5), Inches(4), Inches(3),
         RGBColor(0x1A, 0x05, 0x30))

# Project logo text
add_text(slide, "Split", Inches(1.2), Inches(1.0), Inches(4), Inches(1.4),
         font_size=80, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
add_text(slide, "It", Inches(3.85), Inches(1.0), Inches(2), Inches(1.4),
         font_size=80, bold=True, color=CYBER_PINK, align=PP_ALIGN.LEFT)

add_text(slide, "Expense Splitting Application",
         Inches(1.2), Inches(2.35), Inches(8), Inches(0.5),
         font_size=22, bold=False, color=LIGHT_GRAY, align=PP_ALIGN.LEFT)

add_divider(slide, Inches(2.95), color=NEON_MINT, thickness=3)

add_text(slide, "A Full-Stack MERN Application for Smart Group Expense Management",
         Inches(1.2), Inches(3.1), Inches(9), Inches(0.6),
         font_size=15, bold=False, color=MID_GRAY, align=PP_ALIGN.LEFT)

# Team box
add_rect(slide, Inches(1.2), Inches(4.0), Inches(7.5), Inches(2.8),
         RGBColor(0x1A, 0x1A, 0x2E))
team_shape = slide.shapes.add_shape(9, Inches(1.2), Inches(4.0), Inches(7.5), Inches(2.8))
team_shape.fill.solid()
team_shape.fill.fore_color.rgb = RGBColor(0x16, 0x16, 0x2C)
team_shape.line.color.rgb = ELECTRIC_IND
team_shape.line.width = Pt(1.5)

add_text(slide, "PROJECT TEAM",
         Inches(1.4), Inches(4.1), Inches(5), Inches(0.35),
         font_size=10, bold=True, color=ELECTRIC_IND, align=PP_ALIGN.LEFT)

add_text(slide, "Gagandeep Singh Rathore",
         Inches(1.4), Inches(4.5), Inches(5.5), Inches(0.4),
         font_size=16, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
add_text(slide, "Reg. No: RA2411030030057",
         Inches(1.4), Inches(4.88), Inches(5.5), Inches(0.35),
         font_size=12, bold=False, color=NEON_MINT, align=PP_ALIGN.LEFT)

add_text(slide, "Gauri Sharma",
         Inches(1.4), Inches(5.3), Inches(5.5), Inches(0.4),
         font_size=16, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
add_text(slide, "Reg. No: RA2411030030045",
         Inches(1.4), Inches(5.68), Inches(5.5), Inches(0.35),
         font_size=12, bold=False, color=NEON_MINT, align=PP_ALIGN.LEFT)

add_text(slide, "SRM Institute of Science & Technology  |  2024-25",
         Inches(1.2), Inches(7.05), Inches(9), Inches(0.35),
         font_size=10, bold=False, color=MID_GRAY, align=PP_ALIGN.LEFT)


# ══════════════════════════════════════════════════════════════════
# SLIDE 2 — TABLE OF CONTENTS
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, NEON_MINT)
slide_header(slide, "Table of Contents", "What we'll cover in this presentation", NEON_MINT)

sections = [
    ("01", "Project Overview & Problem Statement", CYBER_PINK),
    ("02", "Technology Stack (Full-Stack MERN)", NEON_MINT),
    ("03", "System Architecture & Project Structure", ELECTRIC_IND),
    ("04", "Backend — Server, Routes & Database", ACCENT_BLUE),
    ("05", "Security Layer — Auth, JWT & Sanitization", CYBER_PINK),
    ("06", "Data Models — User & Expense Schemas", NEON_MINT),
    ("07", "Business Logic — Balance Engine Algorithm", ELECTRIC_IND),
    ("08", "Frontend — React Components & Pages", ACCENT_BLUE),
    ("09", "API Reference & Endpoints", CYBER_PINK),
    ("10", "UI/UX Design System & Theme", NEON_MINT),
    ("11", "Key Features & Capabilities", ELECTRIC_IND),
    ("12", "Summary & Team Details", ACCENT_BLUE),
]

cols = 2
rows_per_col = (len(sections) + 1) // cols
for i, (num, title, accent) in enumerate(sections):
    col = i // rows_per_col
    row = i % rows_per_col
    x = Inches(0.6) + col * Inches(6.5)
    y = Inches(1.55) + row * Inches(0.5)
    add_rect(slide, x, y + Inches(0.06), Inches(0.5), Inches(0.3), accent)
    add_text(slide, num, x + Inches(0.05), y + Inches(0.04), Inches(0.5), Inches(0.32),
             font_size=11, bold=True, color=BG_DARK, align=PP_ALIGN.CENTER)
    add_text(slide, title, x + Inches(0.58), y, Inches(5.5), Inches(0.42),
             font_size=13, bold=False, color=LIGHT_GRAY, align=PP_ALIGN.LEFT)


# ══════════════════════════════════════════════════════════════════
# SLIDE 3 — PROJECT OVERVIEW
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, CYBER_PINK)
slide_header(slide, "01  |  Project Overview", "Problem Statement & Solution", CYBER_PINK)

# Left column — problem
add_rect(slide, Inches(0.5), Inches(1.45), Inches(6.0), Inches(5.7), BG_CARD)
left_card = slide.shapes.add_shape(9, Inches(0.5), Inches(1.45), Inches(6.0), Inches(5.7))
left_card.fill.solid(); left_card.fill.fore_color.rgb = BG_CARD
left_card.line.color.rgb = CYBER_PINK; left_card.line.width = Pt(1.2)

add_text(slide, "⚠  THE PROBLEM",
         Inches(0.65), Inches(1.55), Inches(5.5), Inches(0.38),
         font_size=12, bold=True, color=CYBER_PINK, align=PP_ALIGN.LEFT)

problems = [
    "Managing shared expenses among friends, roommates,",
    "or travel groups is a common source of confusion.",
    "",
    "• Tracking who paid what manually is error-prone",
    "• Calculating net balances across many people is complex",
    "• No single secure, elegant tool for Indian users (₹)",
    "• Splitting unequal amounts requires careful bookkeeping",
    "• Risk of over-payment or under-payment disputes",
    "• No audit trail for past transactions",
]
for i, prob in enumerate(problems):
    add_text(slide, prob,
             Inches(0.65), Inches(2.0) + i * Inches(0.42),
             Inches(5.7), Inches(0.42),
             font_size=12, bold=False,
             color=LIGHT_GRAY if not prob.startswith("•") else WHITE,
             align=PP_ALIGN.LEFT)

# Right column — solution
add_rect(slide, Inches(6.8), Inches(1.45), Inches(6.0), Inches(5.7), BG_CARD)
right_card = slide.shapes.add_shape(9, Inches(6.8), Inches(1.45), Inches(6.0), Inches(5.7))
right_card.fill.solid(); right_card.fill.fore_color.rgb = BG_CARD
right_card.line.color.rgb = NEON_MINT; right_card.line.width = Pt(1.2)

add_text(slide, "✅  THE SOLUTION — SplitIt",
         Inches(6.95), Inches(1.55), Inches(5.7), Inches(0.38),
         font_size=12, bold=True, color=NEON_MINT, align=PP_ALIGN.LEFT)

solutions = [
    "SplitIt is a full-stack MERN web application that",
    "automates group expense management end-to-end.",
    "",
    "• Secure user accounts with JWT authentication",
    "• Add & track shared expenses with flexible splits",
    "• Smart Balance Engine computes net who-owes-whom",
    "• Category tagging (food, rent, transport, etc.)",
    "• Row-level access control — only involved users",
    "  see their own expenses",
    "• Premium Cyber Aurora glassmorphic UI/UX",
    "• Indian Rupee (₹) native support",
]
for i, sol in enumerate(solutions):
    add_text(slide, sol,
             Inches(6.95), Inches(2.0) + i * Inches(0.42),
             Inches(5.7), Inches(0.42),
             font_size=12, bold=False,
             color=LIGHT_GRAY if not sol.startswith("•") else WHITE,
             align=PP_ALIGN.LEFT)


# ══════════════════════════════════════════════════════════════════
# SLIDE 4 — TECHNOLOGY STACK
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, NEON_MINT)
slide_header(slide, "02  |  Technology Stack", "Complete MERN Stack — Frontend, Backend & Tooling", NEON_MINT)

tech_sections = [
    ("FRONTEND", ACCENT_BLUE, [
        ("React 18 (Vite)", "Core UI library with fast HMR dev server"),
        ("React Router DOM v7", "Client-side routing & protected routes"),
        ("Framer Motion v12", "Cinematic animations & micro-interactions"),
        ("Tailwind CSS v3", "Utility-first CSS framework"),
        ("Axios v1.15", "HTTP client with interceptors & auth headers"),
        ("Lucide React", "Icon library — consistent SVG icons"),
        ("React Hot Toast", "Glassmorphic toast notifications"),
    ]),
    ("BACKEND", CYBER_PINK, [
        ("Node.js (ESM)", "JavaScript runtime — ES Modules syntax"),
        ("Express.js v5", "Minimal web framework with async error handling"),
        ("MongoDB (Atlas)", "NoSQL document database"),
        ("Mongoose v9", "ODM — schema validation & query builder"),
        ("JSON Web Tokens", "Stateless authentication (7-day expiry)"),
        ("bcryptjs (salt=12)", "Adaptive password hashing"),
        ("express-validator", "Input validation & sanitization rules"),
    ]),
    ("SECURITY", ELECTRIC_IND, [
        ("Helmet.js v8", "Sets 15+ security HTTP headers automatically"),
        ("CORS", "Origin-locked to http://localhost:5173"),
        ("Custom sanitize.js", "Blocks MongoDB operator injection"),
        ("JWT Guard", "Verifies signature + expiry on all protected routes"),
        ("BOLA Protection", "Row-level ownership check on every mutation"),
        ("select: false", "Password never returned from DB queries"),
        ("Generic error msgs", "Prevents user enumeration attacks"),
    ]),
    ("TOOLING & DEV", ORANGE, [
        ("Vite 8", "Build tool — fast HMR, tree-shaking"),
        ("Nodemon", "Auto-restart on server file changes"),
        ("dotenv", "Environment variable management"),
        ("PostCSS + Autoprefixer", "CSS transformations"),
        ("ESLint", "Code linting & style enforcement"),
        ("ES Modules", "Native import/export — both client & server"),
        ("Git", "Version control"),
    ]),
]

cols_x = [Inches(0.45), Inches(3.75), Inches(7.05), Inches(10.35)]
for ci, (section_name, accent, items) in enumerate(tech_sections):
    x = cols_x[ci]
    card_w = Inches(3.1)
    card = slide.shapes.add_shape(9, x, Inches(1.42), card_w, Inches(5.8))
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent; card.line.width = Pt(1.5)

    header_bar = slide.shapes.add_shape(1, x, Inches(1.42), card_w, Inches(0.42))
    header_bar.fill.solid(); header_bar.fill.fore_color.rgb = accent
    header_bar.line.fill.background()

    add_text(slide, section_name, x + Inches(0.1), Inches(1.45),
             card_w - Inches(0.2), Inches(0.38),
             font_size=11, bold=True, color=BG_DARK, align=PP_ALIGN.CENTER)

    for ri, (tech, desc) in enumerate(items):
        ty = Inches(1.95) + ri * Inches(0.71)
        add_text(slide, tech, x + Inches(0.12), ty, card_w - Inches(0.24), Inches(0.3),
                 font_size=10.5, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
        add_text(slide, desc, x + Inches(0.12), ty + Inches(0.28), card_w - Inches(0.24), Inches(0.38),
                 font_size=8.5, bold=False, color=MID_GRAY, align=PP_ALIGN.LEFT)


# ══════════════════════════════════════════════════════════════════
# SLIDE 5 — SYSTEM ARCHITECTURE
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, ELECTRIC_IND)
slide_header(slide, "03  |  System Architecture", "Layered architecture with separation of concerns", ELECTRIC_IND)

# Architecture diagram as text boxes
layers = [
    ("CLIENT (Browser)", "React 18 + Vite  |  Port 5173", ACCENT_BLUE,
     ["Landing Page (/)  |  Login/Signup (/login)  |  Dashboard (/dashboard)",
      "AuthContext (Global State)  |  useAuth Hook  |  ProtectedRoute Wrapper",
      "Axios API Layer with JWT Bearer Token injection"]),
    ("API GATEWAY (Express.js)", "Node.js Server  |  Port 5000", NEON_MINT,
     ["Helmet (Security Headers)  |  CORS (Origin-locked)  |  JSON Body Parser (1MB limit)",
      "sanitize Middleware (MongoDB Injection Guard)  |  protect Middleware (JWT Verify)",
      "/api/auth  ←→  /api/expenses  ←→  /api/health"]),
    ("DATABASE (MongoDB Atlas)", "Mongoose ODM  |  strictQuery: true", CYBER_PINK,
     ["Users Collection: name, email, password(bcrypt), timestamps",
      "Expenses Collection: desc, amount, paidBy(ref), splitWith[{user,share}], category, date",
      "Indexes on: paidBy, splitWith.user, createdBy — for fast queries"]),
]

for i, (layer_name, subtitle, accent, details) in enumerate(layers):
    y = Inches(1.48) + i * Inches(1.9)
    card = slide.shapes.add_shape(9, Inches(0.45), y, W - Inches(0.9), Inches(1.75))
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent; card.line.width = Pt(1.5)

    label_box = slide.shapes.add_shape(1, Inches(0.45), y, Inches(2.8), Inches(1.75))
    label_box.fill.solid(); label_box.fill.fore_color.rgb = accent
    label_box.fill.fore_color.brightness = -0.3
    label_box.line.fill.background()
    # solid accent left strip
    strip = slide.shapes.add_shape(1, Inches(0.45), y, Inches(0.08), Inches(1.75))
    strip.fill.solid(); strip.fill.fore_color.rgb = accent; strip.line.fill.background()

    add_text(slide, layer_name, Inches(0.65), y + Inches(0.18), Inches(2.5), Inches(0.45),
             font_size=11, bold=True, color=accent, align=PP_ALIGN.LEFT)
    add_text(slide, subtitle, Inches(0.65), y + Inches(0.62), Inches(2.5), Inches(0.35),
             font_size=9, bold=False, color=LIGHT_GRAY, align=PP_ALIGN.LEFT)

    for j, detail in enumerate(details):
        add_text(slide, f"  →  {detail}",
                 Inches(3.45), y + Inches(0.18) + j * Inches(0.47),
                 W - Inches(4.0), Inches(0.45),
                 font_size=10, bold=False, color=LIGHT_GRAY, align=PP_ALIGN.LEFT)

    if i < len(layers) - 1:
        # Arrow between layers
        add_text(slide, "▼",
                 W/2 - Inches(0.3), y + Inches(1.78),
                 Inches(0.6), Inches(0.25),
                 font_size=14, bold=True, color=accent, align=PP_ALIGN.CENTER)

# Project structure
add_text(slide, "PROJECT STRUCTURE",
         Inches(0.45), Inches(7.05), Inches(6), Inches(0.3),
         font_size=9, bold=True, color=MID_GRAY, align=PP_ALIGN.LEFT)
struct_text = "splitIt/  ├── client/ (React+Vite)  │   └── src/ {pages, components, context, hooks, api}  └── server/ (Express) └── {controllers, models, routes, middleware, utils, config}"
add_text(slide, struct_text,
         Inches(0.45), Inches(7.32), W - Inches(0.9), Inches(0.3),
         font_size=8, bold=False, color=MID_GRAY, align=PP_ALIGN.LEFT)


# ══════════════════════════════════════════════════════════════════
# SLIDE 6 — BACKEND DEEP DIVE
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, ACCENT_BLUE)
slide_header(slide, "04  |  Backend — Server, Routes & DB", "Express.js Server Bootstrap & API Routing", ACCENT_BLUE)

# Left — server/index.js code
add_text(slide, "server/index.js — Application Bootstrap",
         Inches(0.5), Inches(1.38), Inches(6.2), Inches(0.32),
         font_size=11, bold=True, color=ACCENT_BLUE)
server_code = """import express from 'express';
import helmet from 'helmet';
import cors from 'cors';
import connectDB from './config/db.js';
import authRoutes from './routes/authRoutes.js';
import expenseRoutes from './routes/expenseRoutes.js';

const app = express();
// Security headers (15+ headers via Helmet)
app.use(helmet());
// CORS locked to Vite dev origin
app.use(cors({ origin: 'http://localhost:5173', credentials: true }));
// JSON body limit prevents DoS
app.use(express.json({ limit: '1mb' }));

app.use('/api/auth', authRoutes);
app.use('/api/expenses', expenseRoutes);

// Global error boundary
app.use((err, _req, res, _next) => {
  res.status(500).json({ error: 'Internal server error' });
});
connectDB().then(() => app.listen(5000));"""
code_box(slide, server_code, Inches(0.5), Inches(1.73), Inches(6.2), Inches(4.1))

# Right — routes explanation
add_text(slide, "Route Architecture",
         Inches(7.0), Inches(1.38), Inches(5.9), Inches(0.32),
         font_size=11, bold=True, color=ACCENT_BLUE)

routes_info = [
    ("Auth Routes  (/api/auth)", CYBER_PINK, [
        "POST /signup  → signupValidation[] → signup()",
        "POST /login   → loginValidation[] → login()",
        "GET  /me      → protect → getMe()",
        "GET  /users/search → protect → searchUsers()",
        "All routes: sanitize middleware applied first",
    ]),
    ("Expense Routes  (/api/expenses)", NEON_MINT, [
        "All routes: protect + sanitize applied globally",
        "GET    /balances → calculateBalances(userId)",
        "POST   /         → createExpense()",
        "GET    /         → getExpenses() — user's expenses only",
        "GET    /:id      → getExpense()  — with BOLA check",
        "PUT    /:id      → updateExpense() — creator only",
        "DELETE /:id      → deleteExpense() — creator only",
    ]),
]

y_off = Inches(1.73)
for (rtitle, accent, ritems) in routes_info:
    card = slide.shapes.add_shape(9, Inches(7.0), y_off, Inches(5.9), Inches(0.35) + len(ritems) * Inches(0.38))
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent; card.line.width = Pt(1)
    strip = slide.shapes.add_shape(1, Inches(7.0), y_off, Inches(0.07), Inches(0.35) + len(ritems) * Inches(0.38))
    strip.fill.solid(); strip.fill.fore_color.rgb = accent; strip.line.fill.background()

    add_text(slide, rtitle, Inches(7.15), y_off + Inches(0.06), Inches(5.6), Inches(0.3),
             font_size=10.5, bold=True, color=accent)
    for j, item in enumerate(ritems):
        add_text(slide, f"  {item}", Inches(7.15), y_off + Inches(0.38) + j * Inches(0.38),
                 Inches(5.6), Inches(0.38), font_size=9.5, bold=False, color=LIGHT_GRAY)
    y_off += Inches(0.4) + len(ritems) * Inches(0.38) + Inches(0.15)

# DB config
add_text(slide, "config/db.js  →  mongoose.set('strictQuery', true)  →  process.exit(1) on connection failure",
         Inches(0.5), Inches(5.88), W - Inches(1.0), Inches(0.35),
         font_size=9.5, bold=False, color=MID_GRAY)


# ══════════════════════════════════════════════════════════════════
# SLIDE 7 — SECURITY LAYER
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, CYBER_PINK)
slide_header(slide, "05  |  Security Layer", "JWT Authentication · Input Sanitization · BOLA Protection", CYBER_PINK)

# JWT Middleware code
add_text(slide, "middleware/authMiddleware.js — JWT Guard",
         Inches(0.5), Inches(1.38), Inches(6.2), Inches(0.32),
         font_size=11, bold=True, color=CYBER_PINK)
auth_code = """const protect = async (req, res, next) => {
  // 1. Extract Bearer token from Authorization header
  const authHeader = req.headers.authorization;
  if (!authHeader || !authHeader.startsWith('Bearer '))
    return res.status(401).json({ error: 'No token' });

  const token = authHeader.split(' ')[1];

  // 2. Verify JWT signature + expiry (throws on failure)
  const decoded = jwt.verify(token, process.env.JWT_SECRET);

  // 3. Hydrate user record (password excluded)
  const user = await User.findById(decoded.userId)
                         .select('-password');
  if (!user)
    return res.status(401).json({ error: 'User not found' });

  // 4. Attach to request for downstream controllers
  req.user = user;
  next();
};"""
code_box(slide, auth_code, Inches(0.5), Inches(1.73), Inches(6.2), Inches(3.7))

# Sanitize middleware code
add_text(slide, "middleware/sanitize.js — MongoDB Injection Guard",
         Inches(0.5), Inches(5.50), Inches(6.2), Inches(0.32),
         font_size=11, bold=True, color=CYBER_PINK)
san_code = """// Recursively strip keys starting with $ or containing .
// This blocks NoSQL operator injection attacks
const sanitizeObject = (obj) => {
  if (typeof obj === 'object') {
    for (const [key, value] of Object.entries(obj)) {
      if (key.startsWith('$') || key.includes('.')) {
        delete obj[key]; // drop dangerous ops
      } else { obj[key] = sanitizeObject(value); }
    }
  }
  return obj;
};"""
code_box(slide, san_code, Inches(0.5), Inches(5.85), Inches(6.2), Inches(1.45))

# Right — security features grid
security_features = [
    ("🔐 JWT Stateless Auth", CYBER_PINK, [
        "Tokens signed with HMAC-SHA256",
        "Configurable expiry (default 7 days)",
        "Secret stored in .env — never in code",
        "Verified on EVERY protected request",
    ]),
    ("🔑 bcrypt Password Hashing", NEON_MINT, [
        "Cost factor: 12 (computationally expensive)",
        "Unique salt per password — rainbow table resistant",
        "select: false — password excluded from all queries",
        "Defence-in-depth: stripped in toJSON transform too",
    ]),
    ("🛡 BOLA / IDOR Prevention", ELECTRIC_IND, [
        "Every GET/PUT/DELETE checks createdBy === req.user._id",
        "Returns 403 if user is not the record owner",
        "Even read operations check if user is 'involved'",
        "Prevents horizontal privilege escalation",
    ]),
    ("🔒 Helmet.js HTTP Headers", ACCENT_BLUE, [
        "X-Content-Type-Options: nosniff",
        "X-Frame-Options: DENY (clickjacking)",
        "Content-Security-Policy headers",
        "Referrer-Policy, HSTS, and more",
    ]),
]

cols_xy = [(Inches(7.0), Inches(1.45)), (Inches(10.15), Inches(1.45)),
           (Inches(7.0), Inches(4.2)),  (Inches(10.15), Inches(4.2))]
for (x, y), (title, accent, items) in zip(cols_xy, security_features):
    card_w = Inches(2.95); card_h = Inches(2.55)
    card = slide.shapes.add_shape(9, x, y, card_w, card_h)
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent; card.line.width = Pt(1.2)
    hbar = slide.shapes.add_shape(1, x, y, card_w, Inches(0.38))
    hbar.fill.solid(); hbar.fill.fore_color.rgb = accent; hbar.line.fill.background()
    add_text(slide, title, x + Inches(0.08), y + Inches(0.04), card_w - Inches(0.16), Inches(0.34),
             font_size=9.5, bold=True, color=BG_DARK)
    for j, item in enumerate(items):
        add_text(slide, f"• {item}", x + Inches(0.1), y + Inches(0.44) + j * Inches(0.5),
                 card_w - Inches(0.2), Inches(0.48), font_size=9, bold=False, color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════════════
# SLIDE 8 — DATA MODELS
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, NEON_MINT)
slide_header(slide, "06  |  Data Models", "Mongoose Schemas — User & Expense Collections", NEON_MINT)

# User schema code
add_text(slide, "models/User.js — User Schema",
         Inches(0.5), Inches(1.38), Inches(6.0), Inches(0.32),
         font_size=11, bold=True, color=NEON_MINT)
user_code = """const userSchema = new mongoose.Schema({
  name: {
    type: String, required: true,
    trim: true, maxlength: 50
  },
  email: {
    type: String, required: true,
    unique: true, lowercase: true,
    match: /^\\S+@\\S+\\.\\S+$/
  },
  password: {
    type: String, required: true,
    minlength: 8,
    select: false   // Never returned in queries
  }
}, { timestamps: true });

// Pre-save: hash pw with bcrypt (salt=12)
userSchema.pre('save', async function() {
  if (!this.isModified('password')) return;
  this.password = await bcrypt.hash(this.password, 12);
});

// Instance method: constant-time compare
userSchema.methods.matchPassword = async (pwd) =>
  bcrypt.compare(pwd, this.password);"""
code_box(slide, user_code, Inches(0.5), Inches(1.73), Inches(6.0), Inches(5.65))

# Expense schema code
add_text(slide, "models/Expense.js — Expense Schema",
         Inches(6.85), Inches(1.38), Inches(6.0), Inches(0.32),
         font_size=11, bold=True, color=NEON_MINT)
expense_code = """const expenseSchema = new mongoose.Schema({
  description: { type: String, required: true,
    trim: true, maxlength: 200 },
  amount: { type: Number, required: true,
    min: 0.01 },
  paidBy: {              // Who paid for this
    type: ObjectId, ref: 'User', required: true
  },
  splitWith: [{          // Array of splits
    user:  { type: ObjectId, ref: 'User' },
    share: { type: Number, min: 0.01 }
  }],
  category: {
    enum: ['food','transport','rent',
           'utilities','entertainment','other'],
    default: 'other'
  },
  date:      { type: Date, default: Date.now },
  createdBy: { type: ObjectId, ref: 'User' }
}, { timestamps: true });

// Indexes for fast participation queries
expenseSchema.index({ paidBy: 1 });
expenseSchema.index({ 'splitWith.user': 1 });
expenseSchema.index({ createdBy: 1 });"""
code_box(slide, expense_code, Inches(6.85), Inches(1.73), Inches(6.0), Inches(5.65))


# ══════════════════════════════════════════════════════════════════
# SLIDE 9 — BALANCE ENGINE
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, ELECTRIC_IND)
slide_header(slide, "07  |  Balance Engine Algorithm", "Smart net-balance calculation across all shared expenses", ELECTRIC_IND)

# Algorithm explanation — left
add_text(slide, "utils/balanceEngine.js  — Algorithm Walkthrough",
         Inches(0.5), Inches(1.38), Inches(6.2), Inches(0.32),
         font_size=11, bold=True, color=ELECTRIC_IND)
balance_code = """export const calculateBalances = async (userId) => {
  // 1. Fetch all expenses involving this user
  const expenses = await Expense.find({
    $or: [{ paidBy: userId },
          { 'splitWith.user': userId }]
  });

  // 2. Build a net-balance map:
  //    counterpartyId → net (+ = they owe you)
  const balanceMap = {};

  for (const expense of expenses) {
    const payerId = expense.paidBy.toString();

    if (payerId === userId) {
      // User paid → each split member owes their share
      for (const split of expense.splitWith) {
        if (split.user == userId) continue; // skip self
        balanceMap[split.user] += split.share;
      }
    } else {
      // Someone else paid → user owes their share
      const userSplit = expense.splitWith
        .find(s => s.user == userId);
      if (userSplit)
        balanceMap[payerId] -= userSplit.share;
    }
  }

  // 3. Filter settled (< ₹0.01), enrich with names,
  //    sort by amount desc, return
  return balanceEntries
    .filter(e => Math.abs(e.amount) >= 0.01)
    .sort((a, b) => b.amount - a.amount);
};"""
code_box(slide, balance_code, Inches(0.5), Inches(1.73), Inches(6.2), Inches(5.65))

# Right — visual example
add_text(slide, "Visual Example",
         Inches(7.0), Inches(1.38), Inches(5.9), Inches(0.32),
         font_size=11, bold=True, color=ELECTRIC_IND)

example_steps = [
    ("SCENARIO", GOLD, [
        "Alice, Bob, Carol go on a trip.",
        "Alice pays ₹3000 for hotel (split: Bob ₹1000, Carol ₹1000)",
        "Bob pays ₹600 for dinner (Alice ₹200, Carol ₹200)",
        "Carol pays ₹900 for transport (Alice ₹300, Bob ₹300)",
    ]),
    ("BALANCE MAP (Alice's view)", NEON_MINT, [
        "Bob  → +₹1000 (hotel) − ₹200 (dinner) = +₹800 (Bob owes Alice)",
        "Carol → +₹1000 (hotel) − ₹300 (transport) = +₹700 (Carol owes Alice)",
    ]),
    ("UI RESULT (BalanceSummary)", ACCENT_BLUE, [
        "🟢  Bob owes you ₹800  (green 'owes_you' card)",
        "🟢  Carol owes you ₹700  (green 'owes_you' card)",
        "Values rounded to 2 decimal places",
        "Sorted highest amount first",
    ]),
    ("KEY DESIGN DECISIONS", CYBER_PINK, [
        "Net balances — avoids duplicate transactions",
        "Floating point: uses Math.abs(amount) < 0.01 threshold",
        "Separate balance endpoint (/api/expenses/balances)",
        "Populated with user names via Mongoose .populate()",
    ]),
]

y_pos = Inches(1.73)
for (title, accent, items) in example_steps:
    card = slide.shapes.add_shape(9, Inches(7.0), y_pos, Inches(5.9), Inches(0.35) + len(items) * Inches(0.4))
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent; card.line.width = Pt(1)
    strip = slide.shapes.add_shape(1, Inches(7.0), y_pos, Inches(0.07), Inches(0.35) + len(items) * Inches(0.4))
    strip.fill.solid(); strip.fill.fore_color.rgb = accent; strip.line.fill.background()
    add_text(slide, title, Inches(7.15), y_pos + Inches(0.04), Inches(5.6), Inches(0.3),
             font_size=10, bold=True, color=accent)
    for j, item in enumerate(items):
        add_text(slide, f" {item}", Inches(7.15), y_pos + Inches(0.36) + j * Inches(0.4),
                 Inches(5.6), Inches(0.38), font_size=9.5, bold=False, color=LIGHT_GRAY)
    y_pos += Inches(0.42) + len(items) * Inches(0.4) + Inches(0.1)


# ══════════════════════════════════════════════════════════════════
# SLIDE 10 — FRONTEND COMPONENTS
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, ACCENT_BLUE)
slide_header(slide, "08  |  Frontend — React Components & Pages", "Component tree, state management & routing", ACCENT_BLUE)

# Pages
add_text(slide, "PAGES", Inches(0.5), Inches(1.42), Inches(4.0), Inches(0.3),
         font_size=10, bold=True, color=ACCENT_BLUE)
pages_info = [
    ("Landing.jsx (/)", "Public marketing page with hero section, feature GlassCards, and auth-state-aware CTAs. Uses Framer Motion staggered entrance."),
    ("Login.jsx (/login)", "Combined Login & Signup form with mode toggle (?mode=signup). Handles JWT storage, AuthContext update, and toast feedback."),
    ("Dashboard.jsx (/dashboard)", "Protected main view. Fetches expenses & balances. Contains: BalanceSummary + ExpenseList + ExpenseModal trigger."),
]
for i, (name, desc) in enumerate(pages_info):
    y = Inches(1.78) + i * Inches(0.95)
    card = slide.shapes.add_shape(9, Inches(0.5), y, Inches(6.0), Inches(0.88))
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = ACCENT_BLUE; card.line.width = Pt(1)
    add_text(slide, name, Inches(0.65), y + Inches(0.05), Inches(5.7), Inches(0.3),
             font_size=10.5, bold=True, color=ACCENT_BLUE)
    add_text(slide, desc, Inches(0.65), y + Inches(0.36), Inches(5.7), Inches(0.48),
             font_size=9, bold=False, color=LIGHT_GRAY)

# Components
add_text(slide, "COMPONENTS", Inches(0.5), Inches(4.68), Inches(6.0), Inches(0.3),
         font_size=10, bold=True, color=NEON_MINT)
components_info = [
    ("ExpenseModal.jsx", "Full CRUD modal. User search with debounce, dynamic split calculation validation, category select, date picker."),
    ("BalanceSummary.jsx", "Horizontal scroll cards. Rose-tinted for 'you owe', emerald for 'owes you'. Staggered Framer Motion reveal."),
    ("ExpenseList.jsx", "Sortable list of expenses with edit/delete controls. Renders populated paidBy and splitWith user names."),
    ("GlassCard.jsx", "Reusable glassmorphic card container with optional Framer Motion entrance delay prop."),
    ("AnimatedButton.jsx", "Primary/glass variants with hover scale + shadow glow animations and Framer Motion whileTap."),
    ("Navbar.jsx", "Sticky glassmorphic nav with user avatar, logout button, and brand logo."),
]
for i, (name, desc) in enumerate(components_info):
    col = i % 2; row = i // 2
    x = Inches(0.5) + col * Inches(6.25)
    y = Inches(5.06) + row * Inches(0.72)
    card = slide.shapes.add_shape(9, x, y, Inches(6.0), Inches(0.65))
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = NEON_MINT; card.line.width = Pt(0.8)
    add_text(slide, name, x + Inches(0.12), y + Inches(0.04), Inches(5.7), Inches(0.25),
             font_size=10, bold=True, color=NEON_MINT)
    add_text(slide, desc, x + Inches(0.12), y + Inches(0.3), Inches(5.7), Inches(0.32),
             font_size=8.5, bold=False, color=LIGHT_GRAY)

# Right — State Management
add_text(slide, "STATE MANAGEMENT", Inches(6.8), Inches(1.42), Inches(6.0), Inches(0.3),
         font_size=10, bold=True, color=ELECTRIC_IND)
state_items = [
    ("AuthContext.jsx", ELECTRIC_IND, [
        "React Context wrapping entire app via <AuthProvider>",
        "Stores: { user, token, loading }",
        "login(token, userData) — saves to localStorage + state",
        "logout() — clears localStorage and redirects",
        "Persists across page refreshes via localStorage",
    ]),
    ("useAuth.js Hook", CYBER_PINK, [
        "Custom hook: const { user, login, logout } = useAuth()",
        "Consumes AuthContext — single source of truth",
        "Used in: ProtectedRoute, PublicRoute, Navbar, Landing",
    ]),
    ("Axios Instance (api/axios.js)", NEON_MINT, [
        "Base URL: http://localhost:5000/api",
        "Request interceptor: auto-attaches Bearer token",
        "Response interceptor: 401 → auto logout + redirect",
        "Configured with withCredentials: true",
    ]),
    ("React Router v7 Routing", ACCENT_BLUE, [
        "ProtectedRoute: redirects to / if no user",
        "PublicRoute: redirects to /dashboard if authenticated",
        "Catch-all (*) → redirects to /",
    ]),
]
y_off = Inches(1.78)
for (title, accent, items) in state_items:
    card_h = Inches(0.3) + len(items) * Inches(0.38)
    card = slide.shapes.add_shape(9, Inches(6.8), y_off, Inches(6.0), card_h)
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent; card.line.width = Pt(1)
    strip = slide.shapes.add_shape(1, Inches(6.8), y_off, Inches(0.07), card_h)
    strip.fill.solid(); strip.fill.fore_color.rgb = accent; strip.line.fill.background()
    add_text(slide, title, Inches(6.97), y_off + Inches(0.04), Inches(5.7), Inches(0.26),
             font_size=10, bold=True, color=accent)
    for j, item in enumerate(items):
        add_text(slide, f" {item}", Inches(6.97), y_off + Inches(0.3) + j * Inches(0.35),
                 Inches(5.7), Inches(0.34), font_size=9, bold=False, color=LIGHT_GRAY)
    y_off += card_h + Inches(0.12)


# ══════════════════════════════════════════════════════════════════
# SLIDE 11 — API REFERENCE
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, CYBER_PINK)
slide_header(slide, "09  |  API Reference & Endpoints", "Complete REST API documentation", CYBER_PINK)

endpoints = [
    # Method, Path, Auth, Description, Body/Params
    ("GET",    "/api/health",               "Public",    "Health check — returns status & timestamp", "—"),
    ("POST",   "/api/auth/signup",           "Public",    "Register new user; returns JWT + user object", "{ name, email, password }"),
    ("POST",   "/api/auth/login",            "Public",    "Authenticate user; returns JWT + user object", "{ email, password }"),
    ("GET",    "/api/auth/me",              "JWT",       "Get current authenticated user profile", "—"),
    ("GET",    "/api/auth/users/search",    "JWT",       "Search users by email (min 3 chars), excludes self", "?email=query"),
    ("GET",    "/api/expenses/balances",    "JWT",       "Calculate net balances — who-owes-whom for auth user", "—"),
    ("POST",   "/api/expenses",             "JWT",       "Create new expense; validates shares == amount", "{ description, amount, paidBy, splitWith[], category, date }"),
    ("GET",    "/api/expenses",             "JWT",       "List all expenses where user is creator/payer/splitWith", "—"),
    ("GET",    "/api/expenses/:id",         "JWT",       "Get single expense — BOLA: must be involved party", "Param: id"),
    ("PUT",    "/api/expenses/:id",         "JWT",       "Update expense — BOLA: only creator can update", "Partial body fields"),
    ("DELETE", "/api/expenses/:id",         "JWT",       "Delete expense — BOLA: only creator can delete", "Param: id"),
]

method_colors = {"GET": NEON_MINT, "POST": ACCENT_BLUE, "PUT": ORANGE, "DELETE": CYBER_PINK}

# Header row
cols_w = [Inches(0.7), Inches(2.9), Inches(0.7), Inches(3.8), Inches(2.5)]
cols_x_ = [Inches(0.4), Inches(1.15), Inches(4.1), Inches(4.85), Inches(8.7)]
headers = ["METHOD", "ENDPOINT", "AUTH", "DESCRIPTION", "BODY / PARAMS"]
for i, (hdr, cx, cw) in enumerate(zip(headers, cols_x_, cols_w)):
    add_text(slide, hdr, cx, Inches(1.42), cw, Inches(0.3),
             font_size=9, bold=True, color=MID_GRAY, align=PP_ALIGN.LEFT)

add_divider(slide, Inches(1.72), color=MID_GRAY, thickness=1)

for ri, (method, path, auth, desc, body) in enumerate(endpoints):
    y = Inches(1.78) + ri * Inches(0.5)
    row_bg_color = RGBColor(0x18, 0x18, 0x30) if ri % 2 == 0 else BG_CARD
    bg = slide.shapes.add_shape(1, Inches(0.4), y, W - Inches(0.8), Inches(0.48))
    bg.fill.solid(); bg.fill.fore_color.rgb = row_bg_color; bg.line.fill.background()

    mc = method_colors.get(method, WHITE)
    add_text(slide, method, Inches(0.45), y + Inches(0.07), Inches(0.65), Inches(0.34),
             font_size=8.5, bold=True, color=mc, align=PP_ALIGN.CENTER)
    add_text(slide, path, Inches(1.15), y + Inches(0.08), Inches(2.9), Inches(0.34),
             font_size=9, bold=False, color=WHITE)
    auth_c = NEON_MINT if auth == "JWT" else LIGHT_GRAY
    add_text(slide, auth, Inches(4.1), y + Inches(0.1), Inches(0.65), Inches(0.3),
             font_size=8, bold=True, color=auth_c, align=PP_ALIGN.CENTER)
    add_text(slide, desc, Inches(4.85), y + Inches(0.08), Inches(3.8), Inches(0.34),
             font_size=8.5, bold=False, color=LIGHT_GRAY)
    add_text(slide, body, Inches(8.7), y + Inches(0.08), Inches(2.5), Inches(0.34),
             font_size=8, bold=False, color=MID_GRAY)


# ══════════════════════════════════════════════════════════════════
# SLIDE 12 — UI/UX DESIGN SYSTEM
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, NEON_MINT)
slide_header(slide, "10  |  UI/UX Design System", "Cyber Aurora Theme — Glassmorphism & Micro-animations", NEON_MINT)

# Color palette
add_text(slide, "COLOR PALETTE — Cyber Aurora",
         Inches(0.5), Inches(1.42), Inches(6.0), Inches(0.32),
         font_size=11, bold=True, color=NEON_MINT)

palette = [
    ("Background", "#0D0D1A", BG_DARK),
    ("Card BG", "#1A1A2E", BG_CARD),
    ("Cyber Pink", "#E63946", CYBER_PINK),
    ("Neon Mint", "#2DC653", NEON_MINT),
    ("Electric Indigo", "#7B2FFF", ELECTRIC_IND),
    ("Accent Cyan", "#00B4D8", ACCENT_BLUE),
    ("White", "#FFFFFF", WHITE),
    ("Mid Gray", "#8888AA", MID_GRAY),
]
for i, (name, hex_val, rgb) in enumerate(palette):
    x = Inches(0.5) + (i % 4) * Inches(1.68)
    y = Inches(1.82) + (i // 4) * Inches(0.88)
    swatch = slide.shapes.add_shape(9, x, y, Inches(1.5), Inches(0.45))
    swatch.fill.solid(); swatch.fill.fore_color.rgb = rgb
    swatch.line.color.rgb = WHITE; swatch.line.width = Pt(0.5)
    add_text(slide, name, x, y + Inches(0.5), Inches(1.5), Inches(0.25),
             font_size=8, bold=False, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
    add_text(slide, hex_val, x, y + Inches(0.72), Inches(1.5), Inches(0.22),
             font_size=7.5, bold=False, color=MID_GRAY, align=PP_ALIGN.CENTER)

# Typography
add_text(slide, "TYPOGRAPHY",
         Inches(0.5), Inches(3.55), Inches(6.0), Inches(0.32),
         font_size=11, bold=True, color=NEON_MINT)
typo_items = [
    "Display Font:  Space Grotesk (font-display) — headings, logo",
    "Body Font:     Inter — body text, descriptions",
    "Code/Terminal: Courier New — code blocks",
    "Sizes:  80px Hero → 32px H1 → 22px H2 → 14px body → 8.5px labels",
]
for i, t in enumerate(typo_items):
    add_text(slide, t, Inches(0.65), Inches(3.92) + i * Inches(0.38),
             Inches(5.7), Inches(0.36), font_size=10.5, bold=False, color=LIGHT_GRAY)

# Animations
add_text(slide, "ANIMATIONS (Framer Motion v12)",
         Inches(0.5), Inches(5.48), Inches(6.0), Inches(0.32),
         font_size=11, bold=True, color=NEON_MINT)
anim_items = [
    "Entry animations: staggerChildren 0.1–0.15s, spring physics",
    "Hero text: opacity 0→1, y 40→0 on mount",
    "BalanceSummary: cards slide in from left with stagger",
    "Buttons: whileHover scale(1.04) + glow shadow, whileTap scale(0.96)",
    "Spinner: border-t-cyber-pink 360° CSS animation for loading states",
]
for i, a in enumerate(anim_items):
    add_text(slide, f"  • {a}", Inches(0.65), Inches(5.85) + i * Inches(0.33),
             Inches(5.7), Inches(0.32), font_size=10, bold=False, color=LIGHT_GRAY)

# Right — Glassmorphism details
add_text(slide, "GLASSMORPHISM UI LANGUAGE",
         Inches(7.0), Inches(1.42), Inches(6.0), Inches(0.32),
         font_size=11, bold=True, color=ELECTRIC_IND)

glass_features = [
    ("GlassCard Component", ELECTRIC_IND, [
        "backdrop-filter: blur(16px)",
        "background: rgba(255,255,255,0.06)",
        "border: 1px solid rgba(255,255,255,0.12)",
        "border-radius: 28px (rounded-4xl)",
        "box-shadow: 0 8px 32px rgba(0,0,0,0.4)",
    ]),
    ("Cyber Pink Glow", CYBER_PINK, [
        "box-shadow: 0 0 24px rgba(230,57,70,0.35)",
        "Used on: Login form, error states, delete buttons",
        "Intensity scales on hover via Framer Motion",
    ]),
    ("Neon Mint Glow", NEON_MINT, [
        "box-shadow: 0 0 24px rgba(45,198,83,0.3)",
        "Used on: Success states, 'owes_you' balance cards",
        "Navbar brand logo on active routes",
    ]),
    ("Toast Notifications", ACCENT_BLUE, [
        "background: rgba(26, 26, 46, 0.9)",
        "backdrop-filter: blur(16px)",
        "border-radius: 16px, border: 1px glass",
        "Positioned: top-center via react-hot-toast",
    ]),
    ("Sticky Navbar", WHITE, [
        "position: sticky, top: 0, z-index: 50",
        "glass-strong class — heavier blur for readability",
        "Wallet icon in cyber-pink gradient badge",
    ]),
    ("Background Aurora", MID_GRAY, [
        "Pure CSS animated gradient orbs",
        "Layered radial gradients in dark navy",
        "No JS for performance — purely CSS @keyframes",
    ]),
]

y_off = Inches(1.82)
for i, (title, accent, items) in enumerate(glass_features):
    col = i % 2; row = i // 2
    x = Inches(7.0) + col * Inches(3.1)
    y = y_off + row * Inches(1.85)
    card_h = Inches(1.72)
    card = slide.shapes.add_shape(9, x, y, Inches(2.9), card_h)
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent; card.line.width = Pt(1)
    hbar = slide.shapes.add_shape(1, x, y, Inches(2.9), Inches(0.32))
    hbar.fill.solid(); hbar.fill.fore_color.rgb = accent; hbar.line.fill.background()
    add_text(slide, title, x + Inches(0.08), y + Inches(0.03), Inches(2.75), Inches(0.28),
             font_size=8.5, bold=True, color=BG_DARK)
    for j, item in enumerate(items):
        add_text(slide, f"• {item}", x + Inches(0.1), y + Inches(0.36) + j * Inches(0.26),
                 Inches(2.75), Inches(0.25), font_size=7.5, bold=False, color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════════════
# SLIDE 13 — KEY FEATURES
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, ELECTRIC_IND)
slide_header(slide, "11  |  Key Features & Capabilities", "End-to-end feature walkthrough", ELECTRIC_IND)

features = [
    ("🔐", "Secure User Authentication", CYBER_PINK, [
        "Email/password signup with validation",
        "JWT tokens stored in localStorage",
        "Protected routes redirect to landing if unauthenticated",
        "Session persists across browser refresh",
        "Generic error messages prevent user enumeration",
    ]),
    ("💰", "Expense Management (Full CRUD)", NEON_MINT, [
        "Add expenses with description, amount, category, date",
        "Search other users by email to add as participants",
        "Flexible splitting: specify each person's exact share",
        "Validation: all shares must exactly equal total amount",
        "Edit or delete your own expenses anytime",
    ]),
    ("📊", "Smart Balance Calculation", ELECTRIC_IND, [
        "Real-time net balance computed on every fetch",
        "Direction: 'owes_you' vs 'you_owe' per counterparty",
        "Filters out settled balances (< ₹0.01 threshold)",
        "Sorted by amount descending for quick overview",
        "Populated with real user names and emails",
    ]),
    ("🏷️", "Expense Categories", ACCENT_BLUE, [
        "6 categories: food, transport, rent, utilities,",
        "  entertainment, other",
        "Mongoose enum validation on server-side",
        "Category displayed on expense cards in the UI",
        "Future-ready for filtering and analytics",
    ]),
    ("🛡️", "Row-Level Access Control", ORANGE, [
        "GET /expenses: only returns your own expenses",
        "GET /expenses/:id: checks if user is creator/payer/split",
        "PUT & DELETE: only the expense creator is authorized",
        "BOLA checks on every single endpoint",
        "403 Forbidden on any unauthorized access",
    ]),
    ("🎨", "Premium Cyber Aurora UI", GOLD, [
        "Glassmorphism: blur, transparency, border glow",
        "Framer Motion spring animations throughout",
        "Fully responsive — mobile, tablet, desktop",
        "Dark-mode only — consistent dark design language",
        "Micro-interactions on every interactive element",
    ]),
]

cols_xy = [
    (Inches(0.4), Inches(1.45)), (Inches(4.6), Inches(1.45)), (Inches(8.8), Inches(1.45)),
    (Inches(0.4), Inches(4.42)), (Inches(4.6), Inches(4.42)), (Inches(8.8), Inches(4.42)),
]
card_w, card_h = Inches(3.95), Inches(2.75)
for (x, y), (icon, title, accent, items) in zip(cols_xy, features):
    card = slide.shapes.add_shape(9, x, y, card_w, card_h)
    card.fill.solid(); card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent; card.line.width = Pt(1.2)
    hbar = slide.shapes.add_shape(1, x, y, card_w, Inches(0.42))
    hbar.fill.solid(); hbar.fill.fore_color.rgb = accent; hbar.line.fill.background()
    add_text(slide, f"{icon}  {title}", x + Inches(0.1), y + Inches(0.04), card_w - Inches(0.2), Inches(0.36),
             font_size=10.5, bold=True, color=BG_DARK)
    for j, item in enumerate(items):
        add_text(slide, f"• {item}", x + Inches(0.12), y + Inches(0.5) + j * Inches(0.43),
                 card_w - Inches(0.24), Inches(0.4), font_size=9.5, bold=False, color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════════════
# SLIDE 14 — SUMMARY & TEAM
# ══════════════════════════════════════════════════════════════════
slide = blank_slide()
fill_bg(slide, BG_DARK)
add_rect(slide, 0, 0, Inches(0.12), H, ACCENT_BLUE)
add_rect(slide, W - Inches(0.12), 0, Inches(0.12), H, CYBER_PINK)
slide_header(slide, "12  |  Summary & Team Details", "Project recap and contributor information", ACCENT_BLUE)

# Summary box left
add_text(slide, "PROJECT SUMMARY",
         Inches(0.5), Inches(1.42), Inches(6.5), Inches(0.32),
         font_size=11, bold=True, color=ACCENT_BLUE)

summary_points = [
    ("Stack", "MERN — MongoDB · Express.js · React 18 · Node.js"),
    ("Frontend", "Vite + React + Tailwind CSS + Framer Motion + Axios"),
    ("Backend", "Express v5 + Mongoose v9 + JWT + bcryptjs + Helmet"),
    ("Auth Flow", "Signup/Login → JWT (7d) → AuthContext → Protected Routes"),
    ("Security", "Helmet · CORS · sanitize · JWT Guard · BOLA checks · bcrypt-12"),
    ("Balance Algo", "Net balance map per counterparty → sorted by amount desc"),
    ("UI Theme", "Cyber Aurora — Glassmorphism + Framer Motion spring animations"),
    ("Data Models", "User (name/email/passwordHash) + Expense (amount/splits/category)"),
    ("API", "11 REST endpoints · 4 public · 7 JWT-protected"),
    ("Routing", "React Router v7 — ProtectedRoute + PublicRoute wrappers"),
    ("Validation", "express-validator (server) + share-sum check on create/update"),
    ("INR Support", "₹ symbol native — Indian locale number formatting"),
]
for i, (key, val) in enumerate(summary_points):
    y = Inches(1.8) + i * Inches(0.42)
    add_text(slide, f"{key}:", Inches(0.6), y, Inches(1.5), Inches(0.4),
             font_size=10, bold=True, color=ACCENT_BLUE)
    add_text(slide, val, Inches(2.15), y, Inches(4.8), Inches(0.4),
             font_size=10, bold=False, color=LIGHT_GRAY)

# Team box right
team_card = slide.shapes.add_shape(9, Inches(7.0), Inches(1.42), Inches(5.9), Inches(5.75))
team_card.fill.solid(); team_card.fill.fore_color.rgb = BG_CARD
team_card.line.color.rgb = ELECTRIC_IND; team_card.line.width = Pt(1.8)

hbar = slide.shapes.add_shape(1, Inches(7.0), Inches(1.42), Inches(5.9), Inches(0.45))
hbar.fill.solid(); hbar.fill.fore_color.rgb = ELECTRIC_IND; hbar.line.fill.background()
add_text(slide, "PROJECT TEAM", Inches(7.1), Inches(1.46), Inches(5.7), Inches(0.38),
         font_size=12, bold=True, color=BG_DARK, align=PP_ALIGN.CENTER)

# Member 1
m1_card = slide.shapes.add_shape(9, Inches(7.2), Inches(2.0), Inches(5.5), Inches(2.2))
m1_card.fill.solid(); m1_card.fill.fore_color.rgb = RGBColor(0x12, 0x12, 0x28)
m1_card.line.color.rgb = CYBER_PINK; m1_card.line.width = Pt(1.2)

add_text(slide, "Gagandeep Singh Rathore",
         Inches(7.35), Inches(2.1), Inches(5.2), Inches(0.48),
         font_size=18, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
add_text(slide, "Registration Number",
         Inches(7.35), Inches(2.6), Inches(3.0), Inches(0.3),
         font_size=10, bold=False, color=MID_GRAY)
add_text(slide, "RA2411030030057",
         Inches(7.35), Inches(2.9), Inches(5.2), Inches(0.42),
         font_size=16, bold=True, color=CYBER_PINK)
add_text(slide, "Role: Lead Developer · Backend & Security Architecture",
         Inches(7.35), Inches(3.3), Inches(5.2), Inches(0.32),
         font_size=9.5, bold=False, color=LIGHT_GRAY)

# Member 2
m2_card = slide.shapes.add_shape(9, Inches(7.2), Inches(4.38), Inches(5.5), Inches(2.2))
m2_card.fill.solid(); m2_card.fill.fore_color.rgb = RGBColor(0x12, 0x12, 0x28)
m2_card.line.color.rgb = NEON_MINT; m2_card.line.width = Pt(1.2)

add_text(slide, "Gauri Sharma",
         Inches(7.35), Inches(4.48), Inches(5.2), Inches(0.48),
         font_size=18, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
add_text(slide, "Registration Number",
         Inches(7.35), Inches(4.98), Inches(3.0), Inches(0.3),
         font_size=10, bold=False, color=MID_GRAY)
add_text(slide, "RA2411030030045",
         Inches(7.35), Inches(5.28), Inches(5.2), Inches(0.42),
         font_size=16, bold=True, color=NEON_MINT)
add_text(slide, "Role: Frontend Developer · UI/UX Design & React Components",
         Inches(7.35), Inches(5.68), Inches(5.2), Inches(0.32),
         font_size=9.5, bold=False, color=LIGHT_GRAY)

add_text(slide, "SRM Institute of Science & Technology  |  Computer Science & Engineering  |  2024–25",
         Inches(7.1), Inches(6.78), Inches(5.7), Inches(0.3),
         font_size=9, bold=False, color=MID_GRAY, align=PP_ALIGN.CENTER)

# Bottom footer
add_rect(slide, 0, H - Inches(0.5), W, Inches(0.5), RGBColor(0x10, 0x10, 0x22))
add_text(slide, "SplitIt  —  A Full-Stack MERN Expense Splitting Application  |  Built with React · Node.js · MongoDB · Express.js",
         Inches(0.3), H - Inches(0.42), W - Inches(0.6), Inches(0.38),
         font_size=9, bold=False, color=MID_GRAY, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════════════════
output_path = r"d:\projects\splitIt\SplitIt_Presentation.pptx"
prs.save(output_path)
print(f"✅ Presentation saved: {output_path}")
print(f"   Slides: {len(prs.slides)}")
