import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import List, Optional, Tuple, Dict
from datetime import datetime
import math
import webbrowser

import numpy as np
from PIL import Image, ImageTk, ImageDraw
try:
	from reportlab.lib.pagesizes import A4
	from reportlab.pdfgen import canvas as pdf_canvas
	from reportlab.lib.units import mm
	from reportlab.lib.utils import ImageReader
except Exception:
	A4 = None
	pdf_canvas = None
	mm = 1
	ImageReader = None

try:
	from ultralytics import YOLO
except Exception as exc:
	YOLO = None


# ============================================================================
# TUMOR-SPECIFIC KNOWLEDGE BASE
# ============================================================================

TUMOR_KNOWLEDGE_BASE = {
	"meningioma": {
		"name": "Meningioma",
		"description": "Typically benign tumor arising from meninges (brain covering)",
		"daily_tips": [
			"Monitor for changes in headache patterns or vision",
			"Avoid head trauma - wear protective gear during activities",
			"Stay hydrated (8-10 glasses water daily)",
			"Limit alcohol and caffeine intake",
			"Maintain consistent sleep schedule (7-8 hours)",
			"Practice stress-reduction techniques (meditation, yoga)"
		],
		"diet_recommendations": [
			"Anti-inflammatory foods: berries, fatty fish, leafy greens",
			"Omega-3 rich foods: salmon, walnuts, flaxseeds",
			"Avoid processed foods and excess sugar",
			"Consider Mediterranean diet pattern",
			"Adequate protein for tissue health"
		],
		"warning_signs": [
			"Sudden severe headache (thunderclap headache)",
			"New onset seizures or worsening seizure activity",
			"Vision changes (double vision, blurriness, loss of vision)",
			"Weakness or numbness in limbs",
			"Changes in personality or cognitive function",
			"Difficulty speaking or understanding speech",
			"Loss of balance or coordination"
		],
		"monitoring": [
			"Keep headache diary with severity scale (1-10)",
			"Document any vision changes immediately",
			"Track mood and cognitive changes",
			"Monitor for seizure activity"
		],
		"medical_actions": [
			"MRI with contrast every 3-6 months initially",
			"Ophthalmology evaluation if near optic structures",
			"Neurosurgical consultation for treatment planning",
			"Consider observation vs surgery vs radiation based on size/location"
		],
		"resources": {
			"support_groups": [
				("Brain Tumor Support Group (ABTA)", "https://www.abta.org/support"),
				("Meningioma Mommas Facebook Group", "https://www.facebook.com/groups/meningiomasurvivors"),
				("American Brain Tumor Association forums", "https://www.abta.org/community")
			],
			"education": [
				("AANS Patient Education: Meningioma", "https://www.neurosurgery.org/meningioma"),
				("Mayo Clinic Meningioma Guide", "https://www.mayoclinic.org/diseases-conditions/meningioma"),
				("Johns Hopkins Medicine - Meningioma", "https://www.hopkinsmedicine.org/health/conditions-and-diseases/meningioma")
			]
		}
	},
	"glioma": {
		"name": "Glioma",
		"description": "Tumor arising from glial cells; varies from low-grade to high-grade (aggressive)",
		"daily_tips": [
			"Take anti-seizure medication exactly as prescribed",
			"Avoid driving if experiencing seizures",
			"Use pillbox organizer for complex medication schedules",
			"Gentle exercise as tolerated (walking, tai chi)",
			"Cognitive exercises: puzzles, reading, memory games",
			"Rest when fatigued - don't push through exhaustion"
		],
		"diet_recommendations": [
			"High-protein diet to maintain strength during treatment",
			"Small, frequent meals if experiencing nausea",
			"Ginger tea for nausea management",
			"Avoid raw/undercooked foods during chemotherapy",
			"Stay well-hydrated (water, clear broths)",
			"Consider ketogenic diet consultation (emerging research)"
		],
		"warning_signs": [
			"New or worsening seizures",
			"Severe persistent headaches not relieved by medication",
			"Sudden confusion or disorientation",
			"Progressive weakness on one side of body",
			"Difficulty with speech or comprehension",
			"Unexplained nausea and vomiting",
			"Changes in vision or eye movement"
		],
		"monitoring": [
			"Daily symptom journal for oncology team",
			"Track seizure frequency and triggers",
			"Monitor cognitive function changes",
			"Document side effects from treatments"
		],
		"medical_actions": [
			"Immediate oncology and neurosurgery referral",
			"MRI with contrast and advanced imaging (PET, spectroscopy)",
			"Tissue diagnosis via biopsy or resection",
			"Molecular/genetic testing of tumor for targeted therapy",
			"Multidisciplinary tumor board evaluation",
			"Radiation oncology consultation",
			"Consider clinical trial eligibility"
		],
		"resources": {
			"support_groups": [
				("Glioblastoma Support Group", "https://virtualtrials.org/support"),
				("National Brain Tumor Society", "https://braintumor.org/community"),
				("Musella Foundation", "https://www.virtualtrials.com")
			],
			"education": [
				("NCI Glioma Information", "https://www.cancer.gov/types/brain/patient/adult-brain-treatment-pdq"),
				("ASCO Glioma Patient Guide", "https://www.cancer.net/cancer-types/brain-tumor"),
				("Glioblastoma Foundation", "https://glioblastomafoundation.org")
			]
		}
	},
	"pituitary": {
		"name": "Pituitary Adenoma",
		"description": "Usually benign tumor of pituitary gland; may affect hormone levels",
		"daily_tips": [
			"Take hormone replacement medications at same time daily",
			"Monitor for vision changes (peripheral vision loss)",
			"Keep glucose monitoring if diabetic or at risk",
			"Wear medical alert bracelet if on hormone replacement",
			"Gradual position changes to avoid dizziness",
			"Regular gentle exercise to maintain bone health"
		],
		"diet_recommendations": [
			"Balanced diet supporting hormonal health",
			"Calcium-rich foods for bone health (dairy, leafy greens)",
			"Adequate iodine intake for thyroid function",
			"Limit sodium if experiencing fluid retention",
			"Small frequent meals if experiencing hypoglycemia",
			"Avoid extreme diets without endocrinologist approval"
		],
		"warning_signs": [
			"Sudden severe headache with vision loss (pituitary apoplexy - EMERGENCY)",
			"Rapid vision changes or loss",
			"Severe fatigue or weakness (adrenal crisis)",
			"Excessive thirst and urination (diabetes insipidus)",
			"Persistent nausea and vomiting",
			"Confusion or altered consciousness",
			"Signs of hormonal imbalance"
		],
		"monitoring": [
			"Regular hormone level testing (as prescribed)",
			"Track menstrual cycles (if applicable)",
			"Monitor blood pressure and glucose",
			"Vision field testing every 3-6 months",
			"Track energy levels and mood changes"
		],
		"medical_actions": [
			"Endocrinology evaluation and hormone testing",
			"MRI pituitary protocol with contrast",
			"Formal visual field testing (perimetry)",
			"Consider medication (cabergoline for prolactinomas)",
			"Neurosurgery consultation for transsphenoidal surgery",
			"Regular follow-up imaging every 6-12 months"
		],
		"resources": {
			"support_groups": [
				("Pituitary Network Association", "https://pituitary.org"),
				("Cushing's Support Group", "https://csrf.net"),
				("Acromegaly Community", "https://acromegalycommunity.org")
			],
			"education": [
				("Pituitary Network Association", "https://pituitary.org/education"),
				("Endocrine Society Resources", "https://www.endocrine.org/patient-engagement"),
				("NIDDK Pituitary Information", "https://www.niddk.nih.gov/health-information/endocrine-diseases")
			]
		}
	},
	"glioblastoma": {
		"name": "Glioblastoma (GBM)",
		"description": "Aggressive grade IV malignant brain tumor requiring intensive multimodal treatment",
		"daily_tips": [
			"Prioritize rest and energy conservation",
			"Accept help from others - don't try to do everything alone",
			"Engage in meaningful activities within energy limits",
			"Consider palliative care consultation early for symptom management",
			"Stay connected with loved ones",
			"Focus on quality of life and comfort"
		],
		"diet_recommendations": [
			"Eat what appeals to you - pleasure matters",
			"High-calorie, high-protein foods to prevent weight loss",
			"Nutritional supplements if appetite poor (Ensure, Boost)",
			"Small frequent meals better tolerated than large meals",
			"Soft foods if swallowing difficulty develops",
			"Keep favorite comfort foods available"
		],
		"warning_signs": [
			"Sudden severe neurological decline",
			"Intractable seizures",
			"Severe headache unrelieved by medication",
			"Profound weakness or paralysis",
			"Difficulty breathing",
			"Loss of consciousness",
			"Severe confusion or agitation"
		],
		"monitoring": [
			"Weekly symptom assessment",
			"Quality of life measures",
			"Pain and symptom control effectiveness",
			"Emotional and spiritual wellbeing",
			"Advance care planning discussions"
		],
		"medical_actions": [
			"URGENT: Immediate neuro-oncology consultation",
			"Maximal safe resection followed by concurrent chemoradiation (Stupp protocol)",
			"Molecular testing (IDH, MGMT, 1p19q status) for prognostication",
			"Clinical trial enrollment if eligible",
			"Palliative care team involvement from diagnosis",
			"Tumor treating fields (Optune) consideration",
			"Regular MRI every 8-12 weeks during treatment"
		],
		"resources": {
			"support_groups": [
				("Glioblastoma Foundation", "https://glioblastomafoundation.org"),
				("Brain Tumor Network", "https://braintumornetwork.org"),
				("Cancer Support Community", "https://www.cancersupportcommunity.org")
			],
			"education": [
				("Glioblastoma Foundation", "https://glioblastomafoundation.org/about-gbm"),
				("ASCO GBM Patient Guide", "https://www.cancer.net/cancer-types/brain-tumor/glioblastoma-and-malignant-astrocytoma"),
				("NCI Glioblastoma Info", "https://www.cancer.gov/types/brain/patient/adult-brain-treatment-pdq")
			]
		}
	}
}

# Default/generic guidance
DEFAULT_TUMOR_INFO = {
	"name": "Brain Lesion",
	"description": "Abnormal growth detected in brain tissue requiring further evaluation",
	"daily_tips": [
		"Monitor for any new or worsening neurological symptoms",
		"Maintain regular medication schedule if prescribed",
		"Avoid activities that could result in head injury",
		"Stay hydrated and maintain balanced nutrition",
		"Get adequate rest and manage stress levels",
		"Keep detailed symptom diary for medical team"
	],
	"diet_recommendations": [
		"Anti-inflammatory diet: colorful vegetables, fruits, whole grains",
		"Omega-3 fatty acids: fish, walnuts, flaxseeds",
		"Adequate hydration (8-10 glasses water daily)",
		"Limit processed foods, excess sugar, and alcohol",
		"Maintain healthy protein intake for tissue repair"
	],
	"warning_signs": [
		"Sudden severe headache",
		"New onset seizures",
		"Vision changes or loss",
		"Weakness or numbness in limbs",
		"Difficulty speaking or understanding speech",
		"Loss of balance or coordination",
		"Changes in personality or behavior",
		"Persistent nausea and vomiting"
	],
	"monitoring": [
		"Keep symptom diary with dates and severity",
		"Track headache patterns and triggers",
		"Monitor cognitive and mood changes",
		"Document any new neurological symptoms"
	],
	"medical_actions": [
		"Complete diagnostic imaging (MRI with contrast)",
		"Neurology or neurosurgery consultation",
		"Consider tissue diagnosis if indicated",
		"Establish baseline neurological assessment",
		"Regular follow-up imaging as recommended"
	],
	"resources": {
		"support_groups": [
			("American Brain Tumor Association", "https://www.abta.org"),
			("National Brain Tumor Society", "https://braintumor.org"),
			("Brain Tumor Network", "https://braintumornetwork.org")
		],
		"education": [
			("ABTA Brain Tumor Education", "https://www.abta.org/about-brain-tumors"),
			("Johns Hopkins Brain Tumor Center", "https://www.hopkinsmedicine.org/neurology_neurosurgery/centers_clinics/brain_tumor"),
			("Mayo Clinic Brain Tumor Info", "https://www.mayoclinic.org/diseases-conditions/brain-tumor")
		]
	}
}


class Detection:
	def __init__(self, xyxy: Tuple[float, float, float, float], conf: float, cls_id: int, mask: Optional[np.ndarray] = None) -> None:
		self.xyxy = xyxy
		self.conf = conf
		self.cls_id = cls_id
		self.mask = mask


class TumorApp(tk.Tk):
	def __init__(self) -> None:
		super().__init__()
		self.title("Medical Brain Tumor Detection System")
		self.geometry("1250x750")
		self.minsize(1100, 650)
		
		# Professional color scheme
		self.configure(bg='#f0f4f8')
		style = ttk.Style()
		style.theme_use('clam')
		
		# Configure professional medical colors
		style.configure('Medical.TFrame', background='#ffffff', relief='flat')
		style.configure('Header.TLabel', background='#2c5f7c', foreground='#ffffff', 
						font=('Segoe UI', 11, 'bold'), padding=10)
		style.configure('Medical.TLabelframe', background='#ffffff', borderwidth=2, relief='solid')
		style.configure('Medical.TLabelframe.Label', background='#ffffff', 
						foreground='#2c5f7c', font=('Segoe UI', 10, 'bold'))
		style.configure('Action.TButton', font=('Segoe UI', 9), padding=8)

		self.model: Optional[YOLO] = None
		self.model_path_var = tk.StringVar(value=self._default_model_path())
		self.image_path_var = tk.StringVar()
		self.name_var = tk.StringVar()
		self.age_var = tk.StringVar()
		self.gender_var = tk.StringVar(value="Male")
		self.patient_id_var = tk.StringVar()
		self.conf_var = tk.DoubleVar(value=0.25)
		self.imgsz_var = tk.IntVar(value=640)

		self.original_image: Optional[Image.Image] = None
		self.annotated_image: Optional[Image.Image] = None
		self.photo_left: Optional[ImageTk.PhotoImage] = None
		self.photo_right: Optional[ImageTk.PhotoImage] = None

		self.class_names = None
		self.results_dir_var = tk.StringVar(value=self._default_results_dir())
		self.photo_results: Optional[ImageTk.PhotoImage] = None

		self.last_seg_mask: Optional[np.ndarray] = None
		self.last_seg_overlay: Optional[Image.Image] = None
		self.last_tumor_crops: List[Image.Image] = []

		self._build_ui()

	def _build_ui(self) -> None:
		# Main container with padding
		main_container = ttk.Frame(self, style='Medical.TFrame')
		main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

		# Header
		header = tk.Frame(main_container, bg='#2c5f7c', height=50)
		header.pack(side=tk.TOP, fill=tk.X, pady=(0, 15))
		header.pack_propagate(False)
		
		title_label = tk.Label(header, text="🏥 BRAIN TUMOR DETECTION & ANALYSIS SYSTEM", 
							   bg='#2c5f7c', fg='#ffffff', 
							   font=('Segoe UI', 14, 'bold'))
		title_label.pack(side=tk.LEFT, padx=20, pady=10)

		# Controls area
		controls = ttk.Frame(main_container, style='Medical.TFrame')
		controls.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))

		# Patient Information Panel
		patient_frame = ttk.LabelFrame(controls, text="📋 Patient Information", 
									   style='Medical.TLabelframe', padding=15)
		patient_frame.pack(side=tk.LEFT, padx=(0, 10), pady=5)

		self._add_labeled_entry(patient_frame, "Patient ID", self.patient_id_var, width=15)
		self._add_labeled_entry(patient_frame, "Full Name", self.name_var, width=20)
		self._add_labeled_entry(patient_frame, "Age", self.age_var, width=6)
		
		gender_row = ttk.Frame(patient_frame)
		gender_row.pack(side=tk.TOP, anchor=tk.W, pady=4)
		ttk.Label(gender_row, text="Gender", font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(0, 10))
		gender_combo = ttk.Combobox(gender_row, textvariable=self.gender_var, 
									values=["Male", "Female", "Other"], width=12, state="readonly")
		gender_combo.pack(side=tk.LEFT)

		# Model Configuration Panel
		model_frame = ttk.LabelFrame(controls, text="⚙️ Model Configuration", 
									 style='Medical.TLabelframe', padding=15)
		model_frame.pack(side=tk.LEFT, padx=10, pady=5)

		self._add_path_selector(model_frame, "Model Path", self.model_path_var, self._choose_model, width=35)
		
		settings_row = ttk.Frame(model_frame)
		settings_row.pack(side=tk.TOP, anchor=tk.W, pady=4)
		ttk.Label(settings_row, text="Confidence", font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(0, 6))
		conf_spin = ttk.Spinbox(settings_row, from_=0.05, to=0.95, increment=0.05, 
							   textvariable=self.conf_var, width=8)
		conf_spin.pack(side=tk.LEFT, padx=(0, 15))
		
		ttk.Label(settings_row, text="Image Size", font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(0, 6))
		imgsz_spin = ttk.Spinbox(settings_row, from_=320, to=1280, increment=64, 
								textvariable=self.imgsz_var, width=8)
		imgsz_spin.pack(side=tk.LEFT)

		# Image Selection and Actions Panel
		action_frame = ttk.LabelFrame(controls, text="🔬 Analysis Actions", 
									  style='Medical.TLabelframe', padding=15)
		action_frame.pack(side=tk.LEFT, padx=10, pady=5, fill=tk.BOTH, expand=True)

		self._add_path_selector(action_frame, "Scan Image", self.image_path_var, 
							   self._choose_image, width=30)

		btn_container = ttk.Frame(action_frame)
		btn_container.pack(side=tk.TOP, anchor=tk.W, pady=(8, 0))

		ttk.Button(btn_container, text="🔄 Load Model", command=self._on_load_model, 
				  style='Action.TButton').pack(side=tk.LEFT, padx=(0, 5))
		ttk.Button(btn_container, text="▶️ Run Analysis", command=self._on_run, 
				  style='Action.TButton').pack(side=tk.LEFT, padx=5)
		ttk.Button(btn_container, text="🔍 Zoom View", command=self._on_zoom, 
				  style='Action.TButton').pack(side=tk.LEFT, padx=5)
		ttk.Button(btn_container, text="✂️ Extract Tumors", command=self._on_extract, 
				  style='Action.TButton').pack(side=tk.LEFT, padx=5)
		ttk.Button(btn_container, text="📄 Generate Report", command=self._on_report, 
				  style='Action.TButton').pack(side=tk.LEFT, padx=5)

		# Display panels with improved styling
		display = ttk.Frame(main_container, style='Medical.TFrame')
		display.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=10)

		left_panel = ttk.LabelFrame(display, text="📷 Original Scan", 
									style='Medical.TLabelframe', padding=10)
		left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
		
		right_panel = ttk.LabelFrame(display, text="🎯 Detection Results", 
									 style='Medical.TLabelframe', padding=10)
		right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))

		self.left_image_label = ttk.Label(left_panel, background='#000000')
		self.left_image_label.pack(fill=tk.BOTH, expand=True)
		
		self.right_image_label = ttk.Label(right_panel, background='#000000')
		self.right_image_label.pack(fill=tk.BOTH, expand=True)

		# Enhanced Recommendation Panel with Scrollbar
		rec_frame = ttk.LabelFrame(main_container, text="💊 Clinical Assessment & Resources", 
								   style='Medical.TLabelframe', padding=15)
		rec_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, pady=(10, 0))
		
		# Create text widget with scrollbar
		text_container = ttk.Frame(rec_frame)
		text_container.pack(fill=tk.BOTH, expand=True)
		
		scrollbar = ttk.Scrollbar(text_container)
		scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
		
		self.recommendation_text = tk.Text(text_container, wrap=tk.WORD, 
										  font=('Segoe UI', 9), 
										  bg='#f8f9fa', fg='#2c3e50',
										  relief='flat', borderwidth=2,
										  yscrollcommand=scrollbar.set,
										  cursor="arrow")
		self.recommendation_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
		scrollbar.config(command=self.recommendation_text.yview)
		
		# Configure tags for clickable links
		self.recommendation_text.tag_config("link", foreground="#0066cc", underline=True)
		self.recommendation_text.tag_bind("link", "<Enter>", lambda e: self.recommendation_text.config(cursor="hand2"))
		self.recommendation_text.tag_bind("link", "<Leave>", lambda e: self.recommendation_text.config(cursor="arrow"))
		self.recommendation_text.tag_bind("link", "<Button-1>", self._on_link_click)
		
		self.recommendation_text.configure(state=tk.DISABLED)

	def _on_link_click(self, event):
		"""Handle clicks on hyperlinks"""
		try:
			# Get the index of the click
			index = self.recommendation_text.index(f"@{event.x},{event.y}")
			# Get all tags at that index
			tags = self.recommendation_text.tag_names(index)
			
			# Find link tags (they store the URL)
			for tag in tags:
				if tag.startswith("link_"):
					url = tag.split("link_", 1)[1]
					webbrowser.open(url)
					break
		except Exception:
			pass

	def _add_labeled_entry(self, parent: tk.Widget, label: str, var: tk.StringVar, width: int = 12) -> None:
		row = ttk.Frame(parent)
		row.pack(side=tk.TOP, anchor=tk.W, pady=4)
		ttk.Label(row, text=label, font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(0, 10))
		entry = ttk.Entry(row, textvariable=var, width=width, font=('Segoe UI', 9))
		entry.pack(side=tk.LEFT)

	def _add_path_selector(self, parent: tk.Widget, label: str, var: tk.StringVar, 
						  chooser, width: int = 40) -> None:
		row = ttk.Frame(parent)
		row.pack(side=tk.TOP, anchor=tk.W, pady=4, fill=tk.X)
		ttk.Label(row, text=label, font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(0, 10))
		entry = ttk.Entry(row, textvariable=var, width=width, font=('Segoe UI', 8))
		entry.pack(side=tk.LEFT, padx=(0, 6), fill=tk.X, expand=True)
		ttk.Button(row, text="Browse", command=chooser).pack(side=tk.LEFT)

	def _choose_model(self) -> None:
		path = filedialog.askopenfilename(title="Select model .pt file", 
										 filetypes=[("PyTorch Weights", "*.pt"), ("All Files", "*.*")])
		if path:
			self.model_path_var.set(path)

	def _choose_image(self) -> None:
		path = filedialog.askopenfilename(title="Select brain scan image", 
										 filetypes=[("Images", "*.jpg;*.jpeg;*.png;*.bmp;*.tif;*.tiff"), 
												   ("All Files", "*.*")])
		if path:
			self.image_path_var.set(path)
			self._load_and_show_original()

	def _load_and_show_original(self) -> None:
		img_path = self.image_path_var.get().strip()
		if not img_path or not os.path.isfile(img_path):
			return
		try:
			self.original_image = Image.open(img_path).convert("RGB")
			self._show_image(self.original_image, target="left")
		except Exception as exc:
			messagebox.showerror("Error", f"Failed to load image: {exc}")

	def _on_load_model(self) -> None:
		if YOLO is None:
			messagebox.showerror("Ultralytics not found", 
							   "Ultralytics is not installed. Please install 'ultralytics' in your environment.")
			return
		model_path = self.model_path_var.get().strip()
		if not model_path or not os.path.isfile(model_path):
			messagebox.showerror("Model not found", "Please select a valid model .pt file.")
			return
		try:
			self.model = YOLO(model_path)
			self.class_names = getattr(self.model, "names", None)
			messagebox.showinfo("Model Loaded", f"✓ Model loaded successfully: {os.path.basename(model_path)}")
		except Exception as exc:
			messagebox.showerror("Error", f"Failed to load model: {exc}")

	def _on_run(self) -> None:
		if self.model is None:
			self._on_load_model()
			if self.model is None:
				return
		img_path = self.image_path_var.get().strip()
		if not img_path or not os.path.isfile(img_path):
			messagebox.showwarning("Image Required", "Please select a brain scan image to analyze.")
			return
		try:
			age_val = int(self.age_var.get()) if self.age_var.get().strip() else None
		except ValueError:
			messagebox.showwarning("Invalid Age", "Please enter a valid integer for age.")
			return

		threading.Thread(target=self._run_inference_thread, 
						args=(img_path, age_val, self.gender_var.get()), daemon=True).start()

	def _run_inference_thread(self, img_path: str, age: Optional[int], gender: str) -> None:
		try:
			results = self.model.predict(source=img_path, imgsz=int(self.imgsz_var.get()), 
										conf=float(self.conf_var.get()), verbose=False)
			detections = self._parse_results(results)
			annotated = self._annotate_image_with_segmentation(Image.open(img_path).convert("RGB"), detections)
			seg_mask, seg_overlay, crops = self._compute_segmentation_and_extractions(
				Image.open(img_path).convert("RGB"), detections)
			metrics = self._compute_tumor_metrics(detections, annotated.size)
			
			def update_ui():
				self.annotated_image = annotated
				self._show_image(annotated, target="right")
				rec_text = self._make_personalized_recommendation(age, gender, detections, annotated.size)
				self._set_recommendation(rec_text)
				self.last_seg_mask = seg_mask
				self.last_seg_overlay = seg_overlay
				self.last_tumor_crops = crops
				self._last_detections = detections
				self._last_metrics = metrics
			self.after(0, update_ui)
		except Exception as exc:
			self.after(0, lambda: self._set_recommendation(f"⚠️ Error during analysis: {exc}"))

	def _parse_results(self, results) -> List[Detection]:
		parsed: List[Detection] = []
		if not results:
			return parsed
		res = results[0]
		boxes = getattr(res, "boxes", None)
		masks = getattr(res, "masks", None)
		
		if self.class_names is None:
			self.class_names = getattr(res, "names", None)

		mask_data = None
		if masks is not None and getattr(masks, "data", None) is not None:
			mask_data = masks.data.cpu().numpy()

		if boxes is not None and getattr(boxes, "xyxy", None) is not None:
			xyxy = boxes.xyxy.cpu().numpy()
			conf = boxes.conf.cpu().numpy() if getattr(boxes, "conf", None) is not None else np.ones((xyxy.shape[0],), dtype=float)
			cls = boxes.cls.cpu().numpy().astype(int) if getattr(boxes, "cls", None) is not None else np.zeros((xyxy.shape[0],), dtype=int)
			for i in range(xyxy.shape[0]):
				mask_i = mask_data[i] if mask_data is not None and i < mask_data.shape[0] else None
				parsed.append(Detection(tuple(map(float, xyxy[i].tolist())), float(conf[i]), int(cls[i]), mask=mask_i))
		return parsed

	def _annotate_image_with_segmentation(self, image: Image.Image, detections: List[Detection]) -> Image.Image:
		annotated = image.copy()
		overlay = Image.new("RGBA", annotated.size, (0, 0, 0, 0))
		overlay_draw = ImageDraw.Draw(overlay)
		draw = ImageDraw.Draw(annotated)

		for det in detections:
			x1, y1, x2, y2 = det.xyxy
			color = (255, 0, 0, 110)
			if det.mask is not None and det.mask.size > 0:
				mask = self._resize_mask_to_image(det.mask, annotated.size)
				ys, xs = np.where(mask > 0.5)
				for y, x in zip(ys, xs):
					overlay.putpixel((int(x), int(y)), color)
			else:
				overlay_draw.rectangle([x1, y1, x2, y2], fill=color)
			
			draw.rectangle([x1, y1, x2, y2], outline=(255, 0, 0), width=3)
			cls_name = self._class_name(det.cls_id)
			label = f"{cls_name} {det.conf:.2f}" if cls_name else f"cls {det.cls_id} {det.conf:.2f}"
			try:
				bbox = overlay_draw.textbbox((0, 0), label)
				text_w = bbox[2] - bbox[0]
				text_h = bbox[3] - bbox[1]
			except Exception:
				text_w = 120
				text_h = 16
			padding = 4
			text_bg = [x1, max(0, y1 - (text_h + 2 * padding)), x1 + text_w + 2 * padding, y1]
			overlay_draw.rectangle(text_bg, fill=(0, 0, 0, 180))
			overlay_draw.text((x1 + padding, y1 - text_h - padding), label, fill=(255, 255, 255, 255))

		annotated = Image.alpha_composite(annotated.convert("RGBA"), overlay)
		return annotated.convert("RGB")

	def _compute_segmentation_and_extractions(self, image: Image.Image, detections: List[Detection]) -> Tuple[Optional[np.ndarray], Optional[Image.Image], List[Image.Image]]:
		if image is None:
			return None, None, []
		w, h = image.size
		mask_union = np.zeros((h, w), dtype=np.uint8)
		overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
		ov = ImageDraw.Draw(overlay)
		crops: List[Image.Image] = []

		for det in detections:
			x1, y1, x2, y2 = map(int, det.xyxy)
			x1 = max(0, min(w - 1, x1))
			y1 = max(0, min(h - 1, y1))
			x2 = max(0, min(w, x2))
			y2 = max(0, min(h, y2))
			if det.mask is not None and det.mask.size > 0:
				resized = self._resize_mask_to_image(det.mask, (w, h))
				mask_union = np.where(resized > 0.5, 1, mask_union)
				ys, xs = np.where(resized > 0.5)
				for y, x in zip(ys, xs):
					overlay.putpixel((int(x), int(y)), (255, 0, 0, 110))
			else:
				ov.rectangle([x1, y1, x2, y2], fill=(255, 0, 0, 110))
				mask_union[y1:y2, x1:x2] = 1
			try:
				crop = image.crop((x1, y1, x2, y2))
				crops.append(crop)
			except Exception:
				pass

		overlay_img = overlay.convert("RGBA") if np.any(mask_union) else None
		return (mask_union if np.any(mask_union) else None, overlay_img, crops)

	def _pixels_to_mm(self, pixels: float, image_size: Tuple[int, int], 
					  assumed_fov_mm: float = 240.0) -> float:
		"""Convert pixels to millimeters based on assumed field of view."""
		width_px = image_size[0]
		mm_per_pixel = assumed_fov_mm / width_px
		return pixels * mm_per_pixel

	def _format_size_measurement(self, width_px: float, height_px: float, 
								 area_px: float, image_size: Tuple[int, int]) -> dict:
		"""Convert pixel measurements to real-world units (mm and cm)."""
		width_mm = self._pixels_to_mm(width_px, image_size)
		height_mm = self._pixels_to_mm(height_px, image_size)
		area_mm2 = self._pixels_to_mm(area_px, image_size) * self._pixels_to_mm(1.0, image_size)
		
		width_cm = width_mm / 10.0
		height_cm = height_mm / 10.0
		area_cm2 = area_mm2 / 100.0
		
		return {
			'width_mm': width_mm,
			'height_mm': height_mm,
			'width_cm': width_cm,
			'height_cm': height_cm,
			'area_mm2': area_mm2,
			'area_cm2': area_cm2
		}

	def _compute_tumor_metrics(self, detections: List[Detection], image_size: Tuple[int, int]) -> List[dict]:
		w, h = image_size
		metrics = []
		for det in detections:
			x1, y1, x2, y2 = det.xyxy
			width = max(0.0, x2 - x1)
			height = max(0.0, y2 - y1)
			area_box = width * height
			area_mask = None
			if det.mask is not None and det.mask.size > 0:
				resized = self._resize_mask_to_image(det.mask, (int(w), int(h)))
				area_mask = float((resized > 0.5).sum())
			
			size_measurements = self._format_size_measurement(width, height, 
															 area_mask if area_mask else area_box, 
															 image_size)
			
			metrics.append({
				"cls_id": det.cls_id,
				"cls_name": self._class_name(det.cls_id),
				"conf": det.conf,
				"bbox": [float(x1), float(y1), float(x2), float(y2)],
				"width_px": float(width),
				"height_px": float(height),
				"area_box_px2": float(area_box),
				"area_mask_px2": float(area_mask) if area_mask is not None else None,
				"width_mm": size_measurements['width_mm'],
				"height_mm": size_measurements['height_mm'],
				"width_cm": size_measurements['width_cm'],
				"height_cm": size_measurements['height_cm'],
				"area_mm2": size_measurements['area_mm2'],
				"area_cm2": size_measurements['area_cm2']
			})
		return metrics

	def _get_tumor_info(self, cls_name: Optional[str]) -> Dict:
		"""Get tumor-specific information from knowledge base."""
		if not cls_name:
			return DEFAULT_TUMOR_INFO
		
		normalized = cls_name.lower().strip()
		
		if normalized in TUMOR_KNOWLEDGE_BASE:
			return TUMOR_KNOWLEDGE_BASE[normalized]
		
		for key in TUMOR_KNOWLEDGE_BASE:
			if key in normalized or normalized in key:
				return TUMOR_KNOWLEDGE_BASE[key]
		
		if 'gbm' in normalized or 'glioblastoma' in normalized:
			return TUMOR_KNOWLEDGE_BASE['glioblastoma']
		if 'pituitary' in normalized or 'adenoma' in normalized:
			return TUMOR_KNOWLEDGE_BASE['pituitary']
		if 'meningioma' in normalized:
			return TUMOR_KNOWLEDGE_BASE['meningioma']
		if 'glioma' in normalized or 'astrocytoma' in normalized:
			return TUMOR_KNOWLEDGE_BASE['glioma']
		
		return DEFAULT_TUMOR_INFO

	def _make_personalized_recommendation(self, age: Optional[int], gender: str, 
										 detections: List[Detection], 
										 image_size: Tuple[int, int]) -> str:
		"""Generate comprehensive personalized recommendation with clickable links."""
		
		patient_name = self.name_var.get().strip() or "Patient"
		age_txt = f", {age} years old" if age is not None else ""
		gender_txt = f", {gender}" if gender else ""
		
		# Store links for click handling
		self._resource_links = {}
		
		if not detections:
			rec = (
				f"📊 CLINICAL ASSESSMENT\n"
				f"Patient: {patient_name}{age_txt}{gender_txt}\n\n"
				"✓ No suspicious lesions detected in the analyzed scan.\n\n"
				"RECOMMENDATION:\n"
				"• Continue routine monitoring and clinical correlation\n"
				"• Follow-up imaging only if symptoms persist\n"
				"• Maintain regular neurological assessments\n\n"
				"⚠️ WHEN TO SEEK IMMEDIATE CARE:\n"
				"• Sudden severe headache (thunderclap headache)\n"
				"• New onset seizures\n"
				"• Vision changes or loss\n"
				"• Weakness or numbness in limbs\n"
				"• Difficulty speaking or confusion"
			)
			return rec
		
		# Get primary tumor information
		primary_det = detections[0]
		cls_name = self._class_name(primary_det.cls_id)
		tumor_info = self._get_tumor_info(cls_name)
		
		# Calculate severity metrics
		area_total = float(self._image_area(image_size))
		count = len(detections)
		largest_area_ratio = 0.0
		max_conf = 0.0
		
		for det in detections:
			x1, y1, x2, y2 = det.xyxy
			box_area = max(0.0, (x2 - x1)) * max(0.0, (y2 - y1))
			largest_area_ratio = max(largest_area_ratio, box_area / area_total)
			max_conf = max(max_conf, det.conf)
		
		# Determine severity
		severity = "low"
		if largest_area_ratio >= 0.20 or max_conf >= 0.85:
			severity = "high"
		elif largest_area_ratio >= 0.05 or max_conf >= 0.65:
			severity = "moderate"
		
		# Build comprehensive recommendation
		sections = []
		
		# 1. Clinical Assessment Header
		sections.append(
			f"📊 CLINICAL ASSESSMENT\n"
			f"Patient: {patient_name}{age_txt}{gender_txt}\n"
			f"Detected: {tumor_info['name']} (n={count})\n"
			f"Confidence: {max_conf*100:.1f}% | Relative Size: {largest_area_ratio*100:.1f}%\n"
		)
		
		# 2. Tumor-Specific Overview
		sections.append(
			f"🎯 ABOUT {tumor_info['name'].upper()}\n"
			f"{tumor_info['description']}\n"
		)
		
		# 3. URGENT RECOMMENDATIONS (gui1 style)
		sections.append("⚕️ URGENT RECOMMENDATIONS")
		if severity == "high":
			sections.append("⚠️ HIGH PRIORITY - Urgent referral recommended:")
		elif severity == "moderate":
			sections.append("⚠️ MODERATE PRIORITY - Prompt specialist evaluation:")
		else:
			sections.append("ℹ️ Recommended evaluations:")
		
		for action in tumor_info['medical_actions'][:6]:
			sections.append(f"  • {action}")
		sections.append("")
		
		# 4. Daily Living Tips
		sections.append("🏠 DAILY LIVING TIPS")
		for tip in tumor_info['daily_tips'][:6]:
			sections.append(f"  • {tip}")
		sections.append("")
		
		# 5. Nutrition Guidance
		sections.append("🎃 NUTRITION GUIDANCE")
		for diet_tip in tumor_info['diet_recommendations'][:5]:
			sections.append(f"  • {diet_tip}")
		sections.append("")
		
		# 6. What to Monitor
		sections.append("📝 WHAT TO MONITOR")
		for monitor in tumor_info['monitoring'][:4]:
			sections.append(f"  • {monitor}")
		sections.append("")
		
		# 7. Warning Signs
		sections.append("⚠️ WARNING SIGNS - SEEK IMMEDIATE CARE IF:")
		for sign in tumor_info['warning_signs'][:7]:
			sections.append(f"  • {sign}")
		sections.append("")
		
		# 8. Patient Resources with clickable links
		sections.append("📚 PATIENT & FAMILY RESOURCES")
		
		if tumor_info['resources'].get('support_groups'):
			sections.append("Support Groups:")
			for name, url in tumor_info['resources']['support_groups'][:3]:
				sections.append(f"  • {name}")
				# self._resource_links[name] = url
		
		if tumor_info['resources'].get('education'):
			sections.append("\nEducational Resources:")
			for name, url in tumor_info['resources']['education'][:3]:
				sections.append(f"  • {name}")
				# self._resource_links[name] = url
		sections.append("")
		
		# 9. Pediatric Note if applicable
		if age is not None and age < 18:
			sections.append(
				"👶 PEDIATRIC CASE NOTE\n"
				"This patient requires specialized pediatric neuro-oncology care.\n"
				"Immediate referral to pediatric specialty center recommended.\n"
			)
		
		
		return "\n".join(sections)

	def _set_recommendation(self, text: str) -> None:
		"""Set recommendation text with clickable hyperlinks."""
		self.recommendation_text.configure(state=tk.NORMAL)
		self.recommendation_text.delete("1.0", tk.END)
		
		# Insert text line by line and make resource names clickable
		lines = text.split('\n')
		for line in lines:
			# Check if this line contains a resource link
			link_found = False
			for resource_name, url in getattr(self, '_resource_links', {}).items():
				if resource_name in line:
					# Split line to insert link
					parts = line.split(resource_name)
					if len(parts) == 2:
						self.recommendation_text.insert(tk.END, parts[0])
						# Insert clickable link
						tag_name = f"link_{url}"
						self.recommendation_text.insert(tk.END, resource_name, (tag_name, "link"))
						self.recommendation_text.insert(tk.END, parts[1] + '\n')
						link_found = True
						break
			
			if not link_found:
				self.recommendation_text.insert(tk.END, line + '\n')
		
		self.recommendation_text.configure(state=tk.DISABLED)

	def _on_report(self) -> None:
		if self.annotated_image is None:
			messagebox.showinfo("Report", "Please run analysis first to generate a report.")
			return
		if pdf_canvas is None:
			messagebox.showerror("Report", "reportlab is not installed. Install with 'pip install reportlab'.")
			return
		
		patient_name = self.name_var.get().strip() or "Patient"
		timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
		default_filename = f"{patient_name.replace(' ', '_')}_Report_{timestamp}.pdf"
		
		path = filedialog.asksaveasfilename(defaultextension=".pdf", 
										   initialfile=default_filename,
										   filetypes=[("PDF", "*.pdf"), ("All Files", "*.*")])
		if not path:
			return
		try:
			self._generate_pdf_report(path)
			messagebox.showinfo("Report Generated", f"✓ Medical report saved successfully:\n{path}")
		except Exception as exc:
			messagebox.showerror("Error", f"Failed to generate report: {exc}")

	def _generate_pdf_report(self, out_path: str) -> None:
		c = pdf_canvas.Canvas(out_path, pagesize=A4)
		page_w, page_h = A4
		margin = 20 * mm
		y = page_h - margin

		# Professional Header
		c.setFillColorRGB(0.17, 0.37, 0.49)
		c.rect(0, page_h - 35*mm, page_w, 35*mm, fill=True, stroke=False)
		
		c.setFillColorRGB(1, 1, 1)
		c.setFont("Helvetica-Bold", 20)
		c.drawString(margin, page_h - 15*mm, "BRAIN TUMOR ANALYSIS REPORT")
		
		c.setFont("Helvetica", 10)
		report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
		c.drawString(margin, page_h - 25*mm, f"Generated: {report_date}")
		
		y = page_h - 40*mm

		# Patient Information
		c.setFillColorRGB(0, 0, 0)
		c.setFont("Helvetica-Bold", 14)
		c.drawString(margin, y, "PATIENT INFORMATION")
		y -= 3*mm
		c.setLineWidth(0.5)
		c.line(margin, y, page_w - margin, y)
		y -= 8*mm

		c.setFont("Helvetica", 11)
		patient_id = self.patient_id_var.get().strip() or "N/A"
		name = self.name_var.get().strip() or "N/A"
		age = self.age_var.get().strip() or "N/A"
		gender = self.gender_var.get().strip() or "N/A"
		
		c.drawString(margin, y, f"Patient ID: {patient_id}")
		y -= 6*mm
		c.drawString(margin, y, f"Name: {name}")
		y -= 6*mm
		c.drawString(margin, y, f"Age: {age} years")
		c.drawString(margin + 60*mm, y, f"Gender: {gender}")
		y -= 12*mm

		# Get detection info
		detections = getattr(self, "_last_detections", [])
		metrics = getattr(self, "_last_metrics", [])
		
		# Tumor-Specific Information
		if detections:
			primary_det = detections[0]
			cls_name = self._class_name(primary_det.cls_id)
			tumor_info = self._get_tumor_info(cls_name)
			
			c.setFont("Helvetica-Bold", 14)
			c.drawString(margin, y, f"DIAGNOSIS: {tumor_info['name'].upper()}")
			y -= 3*mm
			c.line(margin, y, page_w - margin, y)
			y -= 8*mm
			
			c.setFont("Helvetica", 10)
			c.drawString(margin, y, f"{tumor_info['description']}")
			y -= 10*mm

		# Clinical Findings
		c.setFont("Helvetica-Bold", 14)
		c.drawString(margin, y, "CLINICAL FINDINGS")
		y -= 3*mm
		c.line(margin, y, page_w - margin, y)
		y -= 8*mm

		c.setFont("Helvetica", 11)
		
		if detections and metrics:
			c.drawString(margin, y, f"Number of lesions detected: {len(detections)}")
			y -= 8*mm
			
			for i, (det, metric) in enumerate(zip(detections, metrics), 1):
				cls_name = self._class_name(det.cls_id) or f"Class {det.cls_id}"
				conf_pct = det.conf * 100
				
				if y < margin + 60*mm:
					c.showPage()
					y = page_h - margin
					c.setFont("Helvetica", 11)
				
				c.setFont("Helvetica-Bold", 11)
				c.drawString(margin + 5*mm, y, f"Lesion #{i}: {cls_name}")
				y -= 6*mm
				
				c.setFont("Helvetica", 10)
				c.drawString(margin + 10*mm, y, f"• Confidence Level: {conf_pct:.1f}%")
				y -= 5*mm
				
				width_mm = metric['width_mm']
				height_mm = metric['height_mm']
				area_cm2 = metric['area_cm2']
				area_mm2 = metric['area_mm2']
				
				if width_mm >= 10:
					size_str = f"• Dimensions: {metric['width_cm']:.2f} cm × {metric['height_cm']:.2f} cm"
				else:
					size_str = f"• Dimensions: {width_mm:.1f} mm × {height_mm:.1f} mm"
				
				c.drawString(margin + 10*mm, y, size_str)
				y -= 5*mm
				
				if area_cm2 >= 1:
					area_str = f"• Area: {area_cm2:.2f} cm²"
				else:
					area_str = f"• Area: {area_mm2:.1f} mm²"
				
				c.drawString(margin + 10*mm, y, area_str)
				y -= 5*mm
				
				if area_cm2 >= 0.5:
					radius_cm = math.sqrt(area_cm2 / math.pi)
					volume_cm3 = (4.0/3.0) * math.pi * (radius_cm ** 3)
					c.drawString(margin + 10*mm, y, f"• Estimated Volume: {volume_cm3:.2f} cm³ (approx.)")
					y -= 5*mm
				
				y -= 3*mm
		else:
			c.drawString(margin, y, "No suspicious lesions detected in the scan.")
			y -= 7*mm
		
		y -= 5*mm

		# Treatment Recommendation Section
		c.setFont("Helvetica-Bold", 14)
		if y < margin + 80*mm:
			c.showPage()
			y = page_h - margin
		c.drawString(margin, y, "TREATMENT RECOMMENDATION")
		y -= 3*mm
		c.line(margin, y, page_w - margin, y)
		y -= 8*mm

		rec_text = self.recommendation_text.get("1.0", tk.END).strip()
		c.setFont("Helvetica", 10)
		
		# Word wrap the recommendation text
		max_width = page_w - 2*margin - 10*mm
		lines = []
		for paragraph in rec_text.split('\n'):
			if paragraph.strip():
				if paragraph.strip().startswith('•'):
					indent = 5*mm
				elif paragraph.strip().startswith('⚠️') or paragraph.strip().startswith('✓') or paragraph.strip().startswith('ℹ️'):
					indent = 0
				else:
					indent = 0
				
				words = paragraph.split()
				current_line = ""
				for word in words:
					test_line = current_line + " " + word if current_line else word
					if c.stringWidth(test_line, "Helvetica", 10) < (max_width - indent):
						current_line = test_line
					else:
						if current_line:
							lines.append((current_line, indent))
						current_line = word
				if current_line:
					lines.append((current_line, indent))
			else:
				lines.append(("", 0))
		
		for line, indent in lines:
			if y < margin + 15*mm:
				c.showPage()
				y = page_h - margin
				c.setFont("Helvetica", 10)
			c.drawString(margin + indent, y, line)
			y -= 5*mm
		
		y -= 8*mm

		# Imaging Results
		if y < margin + 120*mm:
			c.showPage()
			y = page_h - margin
		
		c.setFont("Helvetica-Bold", 14)
		c.drawString(margin, y, "IMAGING RESULTS")
		y -= 3*mm
		c.line(margin, y, page_w - margin, y)
		y -= 10*mm

		# Annotated Image
		if self.annotated_image is not None:
			c.setFont("Helvetica-Bold", 11)
			c.drawString(margin, y, "Detection Results:")
			y -= 6*mm
			
			ann = self.annotated_image.copy()
			max_w = page_w - 2*margin
			max_h = 85*mm
			img_w, img_h = ann.size
			scale = min(max_w / img_w, max_h / img_h)
			resized = ann.resize((int(img_w * scale), int(img_h * scale)), Image.LANCZOS)
			
			if y - resized.height < margin + 20*mm:
				c.showPage()
				y = page_h - margin
			
			c.drawImage(ImageReader(resized), margin, y - resized.height, 
					   width=resized.width, height=resized.height)
			y -= resized.height + 12*mm

		# Extracted Tumor Regions
		if self.last_tumor_crops:
			if y < margin + 100*mm:
				c.showPage()
				y = page_h - margin
			
			c.setFont("Helvetica-Bold", 11)
			c.drawString(margin, y, "Extracted Tumor Regions:")
			y -= 8*mm
			
			crop_size = 45*mm
			crops_per_row = 3
			x_pos = margin
			row_start_y = y
			
			for i, crop in enumerate(self.last_tumor_crops[:6]):
				if i > 0 and i % crops_per_row == 0:
					y = row_start_y - crop_size - 18*mm
					row_start_y = y
					x_pos = margin
					
					if y < margin + crop_size + 20*mm:
						c.showPage()
						y = page_h - margin
						row_start_y = y
						x_pos = margin
				
				crop_resized = crop.copy()
				crop_resized.thumbnail((int(crop_size), int(crop_size)), Image.LANCZOS)
				
				c.setStrokeColorRGB(0.7, 0.7, 0.7)
				c.setLineWidth(0.5)
				c.rect(x_pos, y - crop_resized.height - 1, 
					  crop_resized.width + 2, crop_resized.height + 2, 
					  stroke=True, fill=False)
				
				c.drawImage(ImageReader(crop_resized), x_pos + 1, y - crop_resized.height,
						   width=crop_resized.width, height=crop_resized.height)
				
				c.setFont("Helvetica", 9)
				c.setFillColorRGB(0, 0, 0)
				
				if metrics and i < len(metrics):
					metric = metrics[i]
					if metric['area_cm2'] >= 1:
						size_label = f"Tumor #{i+1} ({metric['width_cm']:.1f}×{metric['height_cm']:.1f} cm)"
					else:
						size_label = f"Tumor #{i+1} ({metric['width_mm']:.0f}×{metric['height_mm']:.0f} mm)"
				else:
					size_label = f"Tumor #{i+1}"
				
				c.drawString(x_pos, y - crop_resized.height - 5*mm, size_label)
				
				x_pos += crop_size + 8*mm
			
			y = row_start_y - crop_size - 18*mm
			
			if len(self.last_tumor_crops) > 6:
				c.setFont("Helvetica-Oblique", 9)
				c.drawString(margin, y - 5*mm, f"({len(self.last_tumor_crops) - 6} additional tumor regions not shown)")
				y -= 8*mm

		# Measurement Note
		if y < margin + 25*mm:
			c.showPage()
			y = page_h - margin
		
		y -= 5*mm
		c.setFont("Helvetica-Oblique", 9)
		c.setFillColorRGB(0.3, 0.3, 0.3)
		c.drawString(margin, y, "Note: Size measurements are approximate, based on assumed field of view of 240mm (typical brain MRI).")
		y -= 4*mm
		c.drawString(margin, y, "Actual measurements may vary. Clinical correlation and radiologist review recommended.")
		y -= 10*mm

		# Footer with disclaimer
		if y < margin + 30*mm:
			c.showPage()
			y = margin + 25*mm
		else:
			y = margin + 20*mm
		
		c.setFont("Helvetica-Oblique", 8)
		c.setFillColorRGB(0.4, 0.4, 0.4)
		disclaimer = "This report is generated by an AI-assisted detection system and must be reviewed by a qualified medical professional."
		c.drawString(margin, y, disclaimer)
		c.drawString(margin, y - 4*mm, "For clinical use only. Not intended as a substitute for professional medical diagnosis and treatment planning.")
		
		c.setStrokeColorRGB(0.7, 0.7, 0.7)
		c.setLineWidth(0.3)
		c.line(margin, y - 6*mm, page_w - margin, y - 6*mm)
		
		c.showPage()
		c.save()

	def _on_extract(self) -> None:
		if self.original_image is None:
			messagebox.showinfo("Extract", "Please load an image first.")
			return
		if self.last_seg_mask is None and not self.last_tumor_crops:
			messagebox.showinfo("Extract", "Please run analysis first to compute segmentation.")
			return

		win = tk.Toplevel(self)
		win.title("Tumor Segmentation & Extraction")
		win.geometry("1100x800")
		win.configure(bg='#f0f4f8')

		split = ttk.Panedwindow(win, orient=tk.HORIZONTAL)
		split.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

		left = ttk.Labelframe(split, text="Segmentation Overlay", style='Medical.TLabelframe')
		right = ttk.Labelframe(split, text="Extracted Tumor Regions", style='Medical.TLabelframe')
		split.add(left, weight=1)
		split.add(right, weight=1)

		# Overlay canvas
		l_container = ttk.Frame(left)
		l_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
		xs_l = tk.Scrollbar(l_container, orient=tk.HORIZONTAL)
		ys_l = tk.Scrollbar(l_container, orient=tk.VERTICAL)
		canvas_l = tk.Canvas(l_container, xscrollcommand=xs_l.set, yscrollcommand=ys_l.set, 
							background="#000000")
		xs_l.config(command=canvas_l.xview)
		ys_l.config(command=canvas_l.yview)
		ys_l.pack(side=tk.RIGHT, fill=tk.Y)
		xs_l.pack(side=tk.BOTTOM, fill=tk.X)
		canvas_l.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

		try:
			base = self.original_image.convert("RGBA")
			over = self.last_seg_overlay if self.last_seg_overlay is not None else Image.new("RGBA", base.size, (0, 0, 0, 0))
			combo = Image.alpha_composite(base, over).convert("RGB")
			photo_overlay = ImageTk.PhotoImage(combo)
			canvas_l.create_image(0, 0, image=photo_overlay, anchor="nw")
			canvas_l.config(scrollregion=(0, 0, photo_overlay.width(), photo_overlay.height()))
			win._photo_overlay = photo_overlay
		except Exception as exc:
			messagebox.showerror("Error", f"Failed to render overlay: {exc}")

		# Crops grid
		r_container = ttk.Frame(right)
		r_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
		xs_r = tk.Scrollbar(r_container, orient=tk.HORIZONTAL)
		ys_r = tk.Scrollbar(r_container, orient=tk.VERTICAL)
		canvas_r = tk.Canvas(r_container, xscrollcommand=xs_r.set, yscrollcommand=ys_r.set, 
							background="#1e1e1e")
		xs_r.config(command=canvas_r.xview)
		ys_r.config(command=canvas_r.yview)
		ys_r.pack(side=tk.RIGHT, fill=tk.Y)
		xs_r.pack(side=tk.BOTTOM, fill=tk.X)
		canvas_r.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

		grid = ttk.Frame(canvas_r)
		grid_id = canvas_r.create_window((0, 0), window=grid, anchor="nw")

		thumbs: List[ImageTk.PhotoImage] = []
		cols = 3
		pad = 6
		for i, crop in enumerate(self.last_tumor_crops):
			thumb = crop.copy()
			thumb.thumbnail((320, 320), Image.LANCZOS)
			ph = ImageTk.PhotoImage(thumb)
			thumbs.append(ph)
			cell = ttk.Frame(grid, padding=4)
			row = i // cols
			col = i % cols
			cell.grid(row=row, column=col, padx=pad, pady=pad, sticky="nsew")
			lbl = ttk.Label(cell, image=ph)
			lbl.pack()
			
			def make_save(img=crop, idx=i):
				return lambda: self._save_crop(img, idx)
			btn = ttk.Button(cell, text="💾 Save", command=make_save())
			btn.pack(pady=4)

		def on_configure(event):
			canvas_r.configure(scrollregion=canvas_r.bbox("all"))

		grid.bind('<Configure>', on_configure)
		win._thumbs = thumbs

	def _save_crop(self, img: Image.Image, idx: int) -> None:
		try:
			initial = f"tumor_crop_{idx+1}.png"
			path = filedialog.asksaveasfilename(defaultextension=".png", initialfile=initial,
											   filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg;*.jpeg"), 
														 ("All Files", "*.*")])
			if path:
				img.save(path)
				messagebox.showinfo("Saved", f"✓ Tumor region saved: {path}")
		except Exception as exc:
			messagebox.showerror("Error", f"Failed to save crop: {exc}")

	def _class_name(self, cls_id: int) -> Optional[str]:
		try:
			if isinstance(self.class_names, dict):
				return self.class_names.get(cls_id)
			if isinstance(self.class_names, list) and 0 <= cls_id < len(self.class_names):
				return self.class_names[cls_id]
		except Exception:
			return None
		return None

	def _on_zoom(self) -> None:
		if self.annotated_image is None:
			messagebox.showinfo("Zoom", "Please run analysis first to view the annotated image.")
			return
		zoom_factor = 2.0
		big = self.annotated_image.copy()
		w, h = big.size
		big = big.resize((int(w * zoom_factor), int(h * zoom_factor)), resample=Image.NEAREST)

		win = tk.Toplevel(self)
		win.title("Zoomed Detection View")
		win.geometry("900x700")
		win.configure(bg='#f0f4f8')

		container = ttk.Frame(win)
		container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

		x_scroll = tk.Scrollbar(container, orient=tk.HORIZONTAL)
		y_scroll = tk.Scrollbar(container, orient=tk.VERTICAL)
		canvas = tk.Canvas(container, xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set, 
						  background="#000000")
		x_scroll.config(command=canvas.xview)
		y_scroll.config(command=canvas.yview)

		y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
		x_scroll.pack(side=tk.BOTTOM, fill=tk.X)
		canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

		photo = ImageTk.PhotoImage(big)
		img_id = canvas.create_image(0, 0, image=photo, anchor="nw")
		canvas.config(scrollregion=(0, 0, photo.width(), photo.height()))

		win._photo = photo
		win._canvas = canvas
		win._img_id = img_id

	def _resize_mask_to_image(self, mask: np.ndarray, size: Tuple[int, int]) -> np.ndarray:
		mask_img = Image.fromarray((mask * 255).astype(np.uint8))
		mask_img = mask_img.resize(size, resample=Image.NEAREST)
		return np.array(mask_img) / 255.0

	def _show_image(self, img: Image.Image, target: str) -> None:
		label = self.left_image_label if target == "left" else self.right_image_label
		label.update_idletasks()
		w = max(200, label.winfo_width() or 500)
		h = max(200, label.winfo_height() or 400)
		img_copy = img.copy()
		img_copy.thumbnail((w, h), Image.LANCZOS)
		photo = ImageTk.PhotoImage(img_copy)
		label.configure(image=photo)
		if target == "left":
			self.photo_left = photo
		else:
			self.photo_right = photo

	def _image_area(self, size: Tuple[int, int]) -> int:
		return size[0] * size[1]

	def _default_model_path(self) -> str:
		candidates = [
			os.path.join("runs", "detect", "train", "weights", "best.pt"),
			os.path.join("runs", "detect", "train", "weights", "last.pt"),
			"yolov9s.pt",
			"yolo11n.pt",
		]
		for p in candidates:
			if os.path.isfile(p):
				return p
		return ""

	def _default_results_dir(self) -> str:
		base = os.path.join("runs", "detect")
		if not os.path.isdir(base):
			return ""
		subdirs = [os.path.join(base, d) for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]
		if not subdirs:
			return ""
		subdirs.sort(key=lambda d: os.path.getmtime(d), reverse=True)
		return subdirs[0]


def main() -> None:
	app = TumorApp()
	app.mainloop()


if __name__ == "__main__":
	main()