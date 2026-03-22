from flask import Blueprint, render_template, request, jsonify, current_app, send_file, abort, url_for
from flask_login import login_required, current_user
from gruha_alankara.models.models import DesignProject, DesignVersion, db
from gruha_alankara.utils.image_gen import generate_room_design
from gruha_alankara.utils.room_analyzer import analyze_room
from gruha_alankara.utils.report_gen import generate_report
import os, uuid, json
from werkzeug.utils import secure_filename

design_bp = Blueprint('design', __name__)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@design_bp.route('/design/new')
@login_required
def new_design():
    return render_template('design/upload.html')

@design_bp.route('/design/upload', methods=['POST'])
@login_required
def upload():
    if 'room_image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    file = request.files['room_image']
    style = request.form.get('style', 'Modern')
    title = request.form.get('title', 'My Design')
    if not file or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Use PNG, JPG, or WEBP.'}), 400

    filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(upload_path)

    project = DesignProject(
        user_id=current_user.id,
        title=title,
        original_image=filename,
        style=style,
        status='processing'
    )
    db.session.add(project)
    db.session.commit()

    return jsonify({'project_id': project.id, 'redirect': url_for('design.process', project_id=project.id)})

@design_bp.route('/design/<int:project_id>/process')
@login_required
def process(project_id):
    project = DesignProject.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        abort(403)
    return render_template('design/process.html', project=project)

@design_bp.route('/design/<int:project_id>/generate', methods=['POST'])
@login_required
def generate(project_id):
    project = DesignProject.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        abort(403)

    data = request.get_json() or {}
    style = data.get('style', project.style)
    feedback = data.get('feedback', '')

    # Determine version number
    version_num = len(project.versions) + 1
    image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], project.original_image)

    # Analyze room
    analysis = analyze_room(image_path)
    project.room_type = analysis.get('room_type', 'Living Room')
    project.lighting = analysis.get('lighting', 'Natural')
    project.style = style

    # Generate new design
    result = generate_room_design(image_path, style, analysis, feedback,
                                   output_dir=current_app.config['OUTPUT_FOLDER'])

    # Build furniture recommendations & budget
    furniture_recs = build_furniture_recs(style, analysis.get('room_type', 'Living Room'))
    budget_data = build_budget(style, furniture_recs)

    # Save version
    version = DesignVersion(
        project_id=project.id,
        version_number=version_num,
        generated_image=result.get('filename'),
        style=style,
        feedback=feedback,
        prompt_used=result.get('prompt'),
        analysis_data=json.dumps(analysis),
        furniture_recs=json.dumps(furniture_recs),
        budget_data=json.dumps(budget_data)
    )
    db.session.add(version)
    project.status = 'completed'
    db.session.commit()

    # Generate PDF report
    report_path = generate_report(project, version, current_app.config['OUTPUT_FOLDER'])
    version.report_path = report_path
    db.session.commit()

    return jsonify({
        'success': True,
        'version_id': version.id,
        'generated_image': result.get('filename'),
        'analysis': analysis,
        'furniture_recs': furniture_recs,
        'budget': budget_data,
        'report_path': report_path,
        'version_number': version_num
    })

@design_bp.route('/design/<int:project_id>/result/<int:version_id>')
@login_required
def result(project_id, version_id):
    project = DesignProject.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        abort(403)
    version = DesignVersion.query.get_or_404(version_id)
    return render_template('design/result.html', project=project, version=version)

@design_bp.route('/design/<int:project_id>/report/<int:version_id>')
@login_required
def download_report(project_id, version_id):
    project = DesignProject.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        abort(403)
    version = DesignVersion.query.get_or_404(version_id)
    report_file = os.path.join(current_app.config['OUTPUT_FOLDER'], version.report_path)
    if not os.path.exists(report_file):
        abort(404)
    return send_file(report_file, as_attachment=True,
                     download_name=f"GruhaAlankara_Report_v{version.version_number}.pdf")

@design_bp.route('/design/<int:project_id>/delete', methods=['POST'])
@login_required
def delete_project(project_id):
    project = DesignProject.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        abort(403)
    db.session.delete(project)
    db.session.commit()
    return jsonify({'success': True})

def build_furniture_recs(style, room_type):
    catalog = {
        'Modern': {
            'Living Room': [
                {'name': 'Modular Sectional Sofa', 'priority': 'High', 'cost_min': 25000, 'cost_max': 80000, 'description': 'Clean-lined fabric or leather sectional'},
                {'name': 'Tempered Glass Coffee Table', 'priority': 'High', 'cost_min': 8000, 'cost_max': 25000, 'description': 'Geometric metal frame with glass top'},
                {'name': 'Floor-to-Ceiling Shelving', 'priority': 'Medium', 'cost_min': 15000, 'cost_max': 45000, 'description': 'Minimalist open shelves in matte finish'},
                {'name': 'Statement Pendant Light', 'priority': 'Medium', 'cost_min': 5000, 'cost_max': 20000, 'description': 'Geometric or abstract ceiling fixture'},
                {'name': 'Abstract Wall Art', 'priority': 'Low', 'cost_min': 2000, 'cost_max': 15000, 'description': 'Large canvas print or framed photography'},
            ],
            'Bedroom': [
                {'name': 'Platform Bed with Storage', 'priority': 'High', 'cost_min': 20000, 'cost_max': 60000, 'description': 'Low-profile bed with under-bed drawers'},
                {'name': 'Floating Bedside Tables', 'priority': 'High', 'cost_min': 6000, 'cost_max': 18000, 'description': 'Wall-mounted minimalist nightstands'},
                {'name': 'Wardrobe with Mirror Doors', 'priority': 'High', 'cost_min': 30000, 'cost_max': 90000, 'description': 'Built-in style wardrobe with sliding panels'},
                {'name': 'Accent Chair', 'priority': 'Medium', 'cost_min': 8000, 'cost_max': 25000, 'description': 'Egg or barrel chair in corner'},
                {'name': 'Smart LED Strip Lighting', 'priority': 'Low', 'cost_min': 2000, 'cost_max': 8000, 'description': 'Ambient lighting behind headboard'},
            ],
        },
        'Traditional Indian': {
            'Living Room': [
                {'name': 'Carved Teak Wood Sofa Set', 'priority': 'High', 'cost_min': 40000, 'cost_max': 1200000, 'description': 'Handcrafted sofa with silk cushions'},
                {'name': 'Brass Diwan/Daybed', 'priority': 'High', 'cost_min': 25000, 'cost_max': 80000, 'description': 'Traditional low seating with bolsters'},
                {'name': 'Jaali Screen Partition', 'priority': 'Medium', 'cost_min': 15000, 'cost_max': 50000, 'description': 'Ornate lattice divider panel'},
                {'name': 'Brass/Copper Pendant Lamps', 'priority': 'Medium', 'cost_min': 8000, 'cost_max': 30000, 'description': 'Lantern-style or lotus shaped lights'},
                {'name': 'Dhurrie or Kashmiri Rug', 'priority': 'Medium', 'cost_min': 10000, 'cost_max': 60000, 'description': 'Handwoven traditional floor rug'},
            ],
            'Bedroom': [
                {'name': 'Four-Poster Wooden Bed', 'priority': 'High', 'cost_min': 50000, 'cost_max': 150000, 'description': 'Teak or sheesham wood with canopy option'},
                {'name': 'Brass Bedside Lamps', 'priority': 'Medium', 'cost_min': 5000, 'cost_max': 20000, 'description': 'Antique finish table lamps'},
                {'name': 'Hand-painted Wardrobe', 'priority': 'High', 'cost_min': 35000, 'cost_max': 100000, 'description': 'Rajasthani motif painted wardrobe'},
                {'name': 'Embroidered Bedspread', 'priority': 'Medium', 'cost_min': 3000, 'cost_max': 25000, 'description': 'Kantha or phulkari embroidery'},
            ],
        },
        'Minimalist': {
            'Living Room': [
                {'name': 'Low-Profile Linen Sofa', 'priority': 'High', 'cost_min': 18000, 'cost_max': 55000, 'description': 'Neutral toned fabric sofa, simple silhouette'},
                {'name': 'Solid Wood Coffee Table', 'priority': 'High', 'cost_min': 6000, 'cost_max': 20000, 'description': 'Single-slab solid wood, no ornamentation'},
                {'name': 'Washi Paper Floor Lamp', 'priority': 'Medium', 'cost_min': 4000, 'cost_max': 12000, 'description': 'Soft diffused light source'},
                {'name': 'Ceramic Vase Set', 'priority': 'Low', 'cost_min': 1500, 'cost_max': 8000, 'description': 'Neutral toned handmade ceramics'},
            ],
            'Bedroom': [
                {'name': 'Japanese-style Platform Bed', 'priority': 'High', 'cost_min': 15000, 'cost_max': 45000, 'description': 'Floor-level solid wood platform'},
                {'name': 'Open Wardrobe / Clothes Rail', 'priority': 'High', 'cost_min': 5000, 'cost_max': 20000, 'description': 'Minimal exposed storage'},
                {'name': 'Zen Pendant Light', 'priority': 'Medium', 'cost_min': 3000, 'cost_max': 10000, 'description': 'Paper or concrete shade fixture'},
            ],
        },
        'Luxury': {
            'Living Room': [
                {'name': 'Italian Leather Sofa', 'priority': 'High', 'cost_min': 80000, 'cost_max': 500000, 'description': 'Full-grain leather with gold accents'},
                {'name': 'Marble Coffee Table', 'priority': 'High', 'cost_min': 30000, 'cost_max': 150000, 'description': 'Italian Carrara marble top'},
                {'name': 'Crystal Chandelier', 'priority': 'High', 'cost_min': 25000, 'cost_max': 200000, 'description': 'Swarovski-style crystal light fixture'},
                {'name': 'Silk Area Rug', 'priority': 'Medium', 'cost_min': 40000, 'cost_max': 300000, 'description': 'Hand-knotted Persian or Chinese silk'},
                {'name': 'Art Deco Bar Cabinet', 'priority': 'Medium', 'cost_min': 20000, 'cost_max': 80000, 'description': 'Lacquered wood with brass hardware'},
            ],
            'Bedroom': [
                {'name': 'Upholstered King Bed', 'priority': 'High', 'cost_min': 60000, 'cost_max': 250000, 'description': 'Velvet or brocade headboard with gold trim'},
                {'name': 'Walk-in Wardrobe System', 'priority': 'High', 'cost_min': 100000, 'cost_max': 500000, 'description': 'Custom fitted wardrobe with lighting'},
                {'name': 'Vanity Dressing Table', 'priority': 'Medium', 'cost_min': 20000, 'cost_max': 80000, 'description': 'Hollywood mirror with marble top'},
            ],
        }
    }
    recs = catalog.get(style, catalog['Modern'])
    return recs.get(room_type, recs.get('Living Room', []))

def build_budget(style, furniture_recs):
    multipliers = {'Minimalist': 0.7, 'Modern': 1.0, 'Traditional Indian': 1.3, 'Luxury': 2.5}
    m = multipliers.get(style, 1.0)
    items = []
    total_min = 0
    total_max = 0
    for rec in furniture_recs:
        items.append({
            'name': rec['name'],
            'min': rec['cost_min'],
            'max': rec['cost_max'],
            'priority': rec['priority']
        })
        total_min += rec['cost_min']
        total_max += rec['cost_max']

    labor_min = int(total_min * 0.15)
    labor_max = int(total_max * 0.15)
    misc_min = int(total_min * 0.05)
    misc_max = int(total_max * 0.05)

    return {
        'items': items,
        'labor': {'min': labor_min, 'max': labor_max},
        'miscellaneous': {'min': misc_min, 'max': misc_max},
        'total': {
            'min': total_min + labor_min + misc_min,
            'max': total_max + labor_max + misc_max
        },
        'currency': 'INR'
    }
