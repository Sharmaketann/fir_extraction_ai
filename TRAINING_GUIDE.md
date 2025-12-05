# Model Training & Accuracy Improvement Guide

## Overview

This guide explains how to train and improve the FIR extraction system for better accuracy using custom datasets and fine-tuning techniques.

## Current System Architecture

The system uses a **hybrid approach**:

1. **OCR Layer**: PaddleOCR for text extraction
2. **Rule-based Layer**: Regex patterns for structured field extraction
3. **NLP Layer**: Transformers for summarization and entity recognition

## Training Strategies

### 1. Improving OCR Accuracy

#### A. Custom PaddleOCR Training

**Collect Training Data:**

```bash
# Create dataset structure
mkdir -p training_data/ocr/{images,labels}

# Organize your FIR images
training_data/ocr/
├── images/
│   ├── fir_001.jpg
│   ├── fir_002.png
│   └── ...
└── labels/
    ├── fir_001.txt
    ├── fir_002.txt
    └── ...
```

**Label Format (fir_001.txt):**

```
FIR No. (Ĥम खब Đ.): 0440
Date and Time of FIR: 31/12/2021 14:11 वाजता
P.S. (पोलीस ठाणे): कासारवडवली
```

**Training Script:**

```python
# train_ocr.py
import paddleocr
from paddleocr.tools.train import main as train_main

# Configure training parameters
config = {
    'Global': {
        'use_gpu': True,
        'epoch_num': 100,
        'log_smooth_window': 20,
        'print_batch_step': 10,
        'save_model_dir': './output/custom_ocr',
        'save_epoch_step': 10,
        'eval_batch_step': 500,
        'cal_metric_during_train': True,
        'pretrained_model': None,
        'checkpoints': None,
        'save_inference_dir': None,
        'use_visualdl': False,
        'infer_img': None,
        'save_res_path': './output/rec/predicts_rec.txt'
    },
    'Architecture': {
        'model_type': 'rec',
        'algorithm': 'CRNN',
        'Transform': None,
        'Backbone': {
            'name': 'MobileNetV3',
            'scale': 0.5,
            'model_name': 'small'
        },
        'Neck': {
            'name': 'SequenceEncoder',
            'encoder_type': 'rnn',
            'hidden_size': 48
        },
        'Head': {
            'name': 'CTCHead',
            'fc_decay': 0.00001
        }
    },
    'Loss': {
        'name': 'CTCLoss'
    },
    'Optimizer': {
        'name': 'Adam',
        'beta1': 0.9,
        'beta2': 0.999,
        'lr': {
            'name': 'Cosine',
            'learning_rate': 0.001
        },
        'regularizer': {
            'name': 'L2',
            'factor': 0.00001
        }
    },
    'PostProcess': {
        'name': 'CTCLabelDecode'
    },
    'Metric': {
        'name': 'RecMetric',
        'main_indicator': 'acc'
    },
    'Train': {
        'dataset': {
            'name': 'SimpleDataSet',
            'data_dir': './training_data/ocr/',
            'label_file_list': ['./training_data/ocr/train_list.txt'],
            'transforms': [
                {'DecodeImage': {'img_mode': 'BGR', 'channel_first': False}},
                {'RecAug': {}},
                {'CTCLabelEncode': {}},
                {'RecResizeImg': {'image_shape': [3, 32, 320]}},
                {'KeepKeys': {'keep_keys': ['image', 'label', 'length']}}
            ]
        },
        'loader': {
            'shuffle': True,
            'batch_size_per_card': 256,
            'drop_last': True,
            'num_workers': 8
        }
    },
    'Eval': {
        'dataset': {
            'name': 'SimpleDataSet',
            'data_dir': './training_data/ocr/',
            'label_file_list': ['./training_data/ocr/val_list.txt'],
            'transforms': [
                {'DecodeImage': {'img_mode': 'BGR', 'channel_first': False}},
                {'CTCLabelEncode': {}},
                {'RecResizeImg': {'image_shape': [3, 32, 320]}},
                {'KeepKeys': {'keep_keys': ['image', 'label', 'length']}}
            ]
        },
        'loader': {
            'shuffle': False,
            'drop_last': False,
            'batch_size_per_card': 256,
            'num_workers': 4
        }
    }
}

# Save config and train
import yaml
with open('ocr_config.yml', 'w') as f:
    yaml.dump(config, f)

# Run training
train_main('ocr_config.yml')
```

#### B. Image Preprocessing Optimization

**Enhanced Preprocessing Pipeline:**

```python
# enhanced_preprocessing.py
import cv2
import numpy as np
from PIL import Image, ImageEnhance

class EnhancedPreprocessor:
    def __init__(self):
        self.target_dpi = 300

    def enhance_image(self, image_path):
        """Enhanced image preprocessing for better OCR"""
        img = cv2.imread(image_path)

        # 1. Resize to optimal DPI
        img = self.resize_to_dpi(img)

        # 2. Noise reduction
        img = cv2.bilateralFilter(img, 9, 75, 75)

        # 3. Contrast enhancement
        img = self.enhance_contrast(img)

        # 4. Skew correction
        img = self.correct_skew(img)

        # 5. Binarization
        img = self.adaptive_threshold(img)

        return img

    def resize_to_dpi(self, img, target_dpi=300):
        """Resize image to target DPI"""
        height, width = img.shape[:2]
        scale = target_dpi / 150  # Assuming input is 150 DPI
        new_width = int(width * scale)
        new_height = int(height * scale)
        return cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_CUBIC)

    def enhance_contrast(self, img):
        """Enhance image contrast"""
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        l = clahe.apply(l)
        enhanced = cv2.merge([l, a, b])
        return cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)

    def correct_skew(self, img):
        """Correct image skew"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)

        if lines is not None:
            angles = []
            for rho, theta in lines[:10]:
                angle = theta * 180 / np.pi - 90
                angles.append(angle)

            median_angle = np.median(angles)
            if abs(median_angle) > 0.5:
                (h, w) = img.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                img = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

        return img

    def adaptive_threshold(self, img):
        """Apply adaptive thresholding"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
```

### 2. Improving Rule-Based Extraction

#### A. Pattern Learning from Data

**Collect and Analyze Patterns:**

```python
# pattern_analyzer.py
import re
from collections import Counter
import json

class PatternLearner:
    def __init__(self):
        self.field_patterns = {}

    def analyze_documents(self, documents):
        """Analyze multiple FIR documents to learn patterns"""
        for doc in documents:
            self.extract_patterns(doc['text'], doc['labels'])

    def extract_patterns(self, text, labels):
        """Extract patterns from labeled text"""
        for field, value in labels.items():
            if value and field not in self.field_patterns:
                self.field_patterns[field] = []

            # Find context around the value
            pattern = self.find_pattern_context(text, value, field)
            if pattern:
                self.field_patterns[field].append(pattern)

    def find_pattern_context(self, text, value, field):
        """Find pattern context for a field value"""
        # Escape special regex characters in value
        escaped_value = re.escape(str(value))

        # Look for the value in text
        match = re.search(escaped_value, text, re.IGNORECASE)
        if match:
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            context = text[start:end]

            # Generate pattern
            pattern = self.generate_pattern(context, value, field)
            return pattern

        return None

    def generate_pattern(self, context, value, field):
        """Generate regex pattern from context"""
        # Replace the actual value with a capture group
        pattern = context.replace(str(value), r'([^\\n\\r]+)')

        # Escape special characters except our capture group
        pattern = re.escape(pattern).replace(r'\\([^\\n\\r]+\\)', r'([^\\n\\r]+)')

        return pattern

    def get_optimized_patterns(self):
        """Get most common patterns for each field"""
        optimized = {}
        for field, patterns in self.field_patterns.items():
            # Count pattern frequency
            pattern_counts = Counter(patterns)
            # Get top 3 most common patterns
            optimized[field] = [p for p, c in pattern_counts.most_common(3)]

        return optimized

# Usage
learner = PatternLearner()
documents = [
    {
        'text': 'FIR document text...',
        'labels': {
            'fir_no': '0440',
            'complainant_name': 'John Doe',
            'police_station': 'Station Name'
        }
    }
    # Add more documents...
]

learner.analyze_documents(documents)
optimized_patterns = learner.get_optimized_patterns()

# Update extractor_rules.py with learned patterns
```

#### B. Dynamic Pattern Updates

**Adaptive Pattern System:**

```python
# adaptive_patterns.py
import json
import os
from datetime import datetime

class AdaptivePatternManager:
    def __init__(self, patterns_file='learned_patterns.json'):
        self.patterns_file = patterns_file
        self.patterns = self.load_patterns()
        self.success_rates = {}

    def load_patterns(self):
        """Load existing patterns"""
        if os.path.exists(self.patterns_file):
            with open(self.patterns_file, 'r') as f:
                return json.load(f)
        return {}

    def save_patterns(self):
        """Save patterns to file"""
        with open(self.patterns_file, 'w') as f:
            json.dump(self.patterns, f, indent=2)

    def add_successful_extraction(self, field, pattern, text, extracted_value):
        """Record successful extraction"""
        pattern_id = hash(pattern)
        if pattern_id not in self.success_rates:
            self.success_rates[pattern_id] = {'successes': 0, 'attempts': 0, 'pattern': pattern}

        self.success_rates[pattern_id]['successes'] += 1
        self.success_rates[pattern_id]['attempts'] += 1

        # Update patterns if success rate is high
        if self.success_rates[pattern_id]['successes'] / self.success_rates[pattern_id]['attempts'] > 0.8:
            if field not in self.patterns:
                self.patterns[field] = []

            if pattern not in self.patterns[field]:
                self.patterns[field].append(pattern)
                self.save_patterns()

    def get_best_patterns(self, field):
        """Get best performing patterns for a field"""
        if field in self.patterns:
            return self.patterns[field]
        return []
```

### 3. Fine-tuning NLP Models

#### A. Custom NER Training

**Training Custom NER Model:**

```python
# train_ner.py
import spacy
from spacy.training import Example
import random

def create_training_data():
    """Create training data for FIR-specific entities"""
    TRAIN_DATA = [
        ("FIR No. 0440 dated 31/12/2021", {
            "entities": [(8, 12, "FIR_NO"), (19, 29, "DATE")]
        }),
        ("Complainant: John Doe, Age: 30", {
            "entities": [(12, 20, "PERSON"), (27, 29, "AGE")]
        }),
        ("Police Station: Kasarwadavali", {
            "entities": [(16, 29, "POLICE_STATION")]
        }),
        # Add more training examples...
    ]
    return TRAIN_DATA

def train_ner_model():
    """Train custom NER model for FIR entities"""
    # Create blank model
    nlp = spacy.blank("en")

    # Add NER component
    ner = nlp.add_pipe("ner")

    # Add labels
    labels = ["FIR_NO", "DATE", "PERSON", "POLICE_STATION", "ACCUSED", "SECTION", "ACT"]
    for label in labels:
        ner.add_label(label)

    # Get training data
    train_data = create_training_data()

    # Train the model
    nlp.begin_training()

    for epoch in range(100):
        random.shuffle(train_data)
        losses = {}

        for text, annotations in train_data:
            example = Example.from_dict(nlp.make_doc(text), annotations)
            nlp.update([example], losses=losses)

        print(f"Epoch {epoch}, Losses: {losses}")

    # Save model
    nlp.to_disk("./models/fir_ner_model")
    return nlp

# Train and save model
model = train_ner_model()
```

#### B. Fine-tuning Summarization

**Custom Summarization Training:**

```python
# train_summarization.py
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    Trainer,
    TrainingArguments,
    DataCollatorForSeq2Seq
)
from datasets import Dataset
import torch

class FIRSummarizationTrainer:
    def __init__(self):
        self.model_name = "facebook/bart-base"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)

    def prepare_data(self, incidents, summaries):
        """Prepare training data"""
        dataset = Dataset.from_dict({
            'input_text': incidents,
            'target_text': summaries
        })

        def preprocess_function(examples):
            inputs = [f"summarize: {text}" for text in examples['input_text']]
            model_inputs = self.tokenizer(inputs, max_length=1024, truncation=True, padding=True)

            with self.tokenizer.as_target_tokenizer():
                labels = self.tokenizer(examples['target_text'], max_length=150, truncation=True, padding=True)

            model_inputs["labels"] = labels["input_ids"]
            return model_inputs

        return dataset.map(preprocess_function, batched=True)

    def train(self, train_dataset, eval_dataset):
        """Train the summarization model"""
        training_args = TrainingArguments(
            output_dir="./models/fir_summarizer",
            evaluation_strategy="epoch",
            learning_rate=2e-5,
            per_device_train_batch_size=4,
            per_device_eval_batch_size=4,
            num_train_epochs=3,
            weight_decay=0.01,
            save_total_limit=2,
            predict_with_generate=True,
            logging_dir="./logs",
            logging_steps=100,
        )

        data_collator = DataCollatorForSeq2Seq(
            self.tokenizer,
            model=self.model,
            return_tensors="pt"
        )

        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            tokenizer=self.tokenizer,
            data_collator=data_collator,
        )

        trainer.train()
        trainer.save_model()

# Usage
trainer = FIRSummarizationTrainer()

# Prepare your data
incidents = ["Long incident description 1...", "Long incident description 2..."]
summaries = ["Short summary 1", "Short summary 2"]

train_data = trainer.prepare_data(incidents[:80], summaries[:80])
eval_data = trainer.prepare_data(incidents[80:], summaries[80:])

trainer.train(train_data, eval_data)
```

### 4. Data Collection & Annotation

#### A. Data Collection Strategy

**Systematic Data Collection:**

```python
# data_collector.py
import os
import json
from datetime import datetime

class FIRDataCollector:
    def __init__(self, data_dir="training_data"):
        self.data_dir = data_dir
        self.ensure_directories()

    def ensure_directories(self):
        """Create necessary directories"""
        dirs = [
            f"{self.data_dir}/raw_documents",
            f"{self.data_dir}/processed_text",
            f"{self.data_dir}/annotations",
            f"{self.data_dir}/validation"
        ]
        for dir_path in dirs:
            os.makedirs(dir_path, exist_ok=True)

    def add_document(self, file_path, metadata=None):
        """Add a new FIR document to the dataset"""
        doc_id = f"fir_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Copy document
        import shutil
        dest_path = f"{self.data_dir}/raw_documents/{doc_id}{os.path.splitext(file_path)[1]}"
        shutil.copy2(file_path, dest_path)

        # Create metadata file
        metadata = metadata or {}
        metadata.update({
            'doc_id': doc_id,
            'original_path': file_path,
            'added_date': datetime.now().isoformat(),
            'status': 'pending_annotation'
        })

        with open(f"{self.data_dir}/annotations/{doc_id}_metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)

        return doc_id

    def create_annotation_template(self, doc_id):
        """Create annotation template for a document"""
        template = {
            'doc_id': doc_id,
            'basic_information': {
                'fir_no': '',
                'fir_date': '',
                'fir_time': '',
                'police_station': '',
                'district': '',
                'year': ''
            },
            'complainant_details': {
                'name': '',
                'father_husband_name': '',
                'date_of_birth': '',
                'nationality': '',
                'occupation': '',
                'phone': '',
                'address': ''
            },
            'incident_details': {
                'occurrence_date': '',
                'occurrence_time': '',
                'place_of_occurrence': '',
                'information_type': '',
                'description': ''
            },
            'legal_sections': {
                'acts_and_sections': []
            },
            'accused_information': {
                'accused_details': []
            },
            'quality_score': 0,  # 1-10 scale
            'annotation_notes': ''
        }

        with open(f"{self.data_dir}/annotations/{doc_id}_template.json", 'w') as f:
            json.dump(template, f, indent=2)

        return template
```

#### B. Annotation Guidelines

**Create Annotation Guidelines:**

```markdown
# FIR Annotation Guidelines

## Quality Standards

- **High Quality (8-10)**: All major fields clearly visible and extractable
- **Medium Quality (5-7)**: Most fields visible, some OCR challenges
- **Low Quality (1-4)**: Poor image quality, many fields unreadable

## Field Extraction Rules

1. **FIR Number**: Extract exact number, include leading zeros
2. **Dates**: Use DD/MM/YYYY format consistently
3. **Names**: Include full names as written, preserve original script
4. **Addresses**: Extract complete address, include all components
5. **Legal Sections**: List all acts and sections mentioned

## Common Issues

- Mixed Hindi/English text
- Handwritten portions
- Stamps and signatures overlapping text
- Poor scan quality
```

### 5. Continuous Learning System

#### A. Feedback Loop Implementation

**Feedback Collection System:**

```python
# feedback_system.py
import json
from datetime import datetime

class FeedbackSystem:
    def __init__(self, feedback_file="feedback.json"):
        self.feedback_file = feedback_file
        self.feedback_data = self.load_feedback()

    def load_feedback(self):
        """Load existing feedback"""
        try:
            with open(self.feedback_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def save_feedback(self):
        """Save feedback to file"""
        with open(self.feedback_file, 'w') as f:
            json.dump(self.feedback_data, f, indent=2)

    def record_extraction_feedback(self, doc_id, extracted_data, user_corrections, confidence_score):
        """Record feedback on extraction results"""
        feedback_entry = {
            'timestamp': datetime.now().isoformat(),
            'doc_id': doc_id,
            'extracted_data': extracted_data,
            'user_corrections': user_corrections,
            'confidence_score': confidence_score,
            'accuracy_score': self.calculate_accuracy(extracted_data, user_corrections)
        }

        self.feedback_data.append(feedback_entry)
        self.save_feedback()

        # Trigger retraining if enough feedback collected
        if len(self.feedback_data) % 100 == 0:
            self.trigger_retraining()

    def calculate_accuracy(self, extracted, corrected):
        """Calculate accuracy score"""
        total_fields = len(corrected)
        correct_fields = sum(1 for k, v in corrected.items()
                           if extracted.get(k) == v)
        return correct_fields / total_fields if total_fields > 0 else 0

    def trigger_retraining(self):
        """Trigger model retraining with new feedback"""
        print("Triggering model retraining with latest feedback...")
        # Implement retraining logic here
```

### 6. Performance Monitoring

#### A. Accuracy Tracking

**Performance Monitoring System:**

```python
# performance_monitor.py
import json
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

class PerformanceMonitor:
    def __init__(self, metrics_file="performance_metrics.json"):
        self.metrics_file = metrics_file
        self.metrics = self.load_metrics()

    def load_metrics(self):
        """Load performance metrics"""
        try:
            with open(self.metrics_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {'extractions': [], 'field_accuracy': {}}

    def record_extraction(self, doc_id, confidence_score, processing_time, field_accuracies):
        """Record extraction performance"""
        extraction_record = {
            'timestamp': datetime.now().isoformat(),
            'doc_id': doc_id,
            'confidence_score': confidence_score,
            'processing_time': processing_time,
            'field_accuracies': field_accuracies
        }

        self.metrics['extractions'].append(extraction_record)

        # Update field accuracy tracking
        for field, accuracy in field_accuracies.items():
            if field not in self.metrics['field_accuracy']:
                self.metrics['field_accuracy'][field] = []
            self.metrics['field_accuracy'][field].append(accuracy)

        self.save_metrics()

    def save_metrics(self):
        """Save metrics to file"""
        with open(self.metrics_file, 'w') as f:
            json.dump(self.metrics, f, indent=2)

    def generate_performance_report(self):
        """Generate performance analysis report"""
        if not self.metrics['extractions']:
            return "No performance data available"

        recent_extractions = [
            e for e in self.metrics['extractions']
            if datetime.fromisoformat(e['timestamp']) > datetime.now() - timedelta(days=30)
        ]

        avg_confidence = np.mean([e['confidence_score'] for e in recent_extractions])
        avg_processing_time = np.mean([e['processing_time'] for e in recent_extractions])

        field_performance = {}
        for field, accuracies in self.metrics['field_accuracy'].items():
            field_performance[field] = {
                'avg_accuracy': np.mean(accuracies[-100:]),  # Last 100 extractions
                'trend': 'improving' if len(accuracies) > 10 and
                        np.mean(accuracies[-10:]) > np.mean(accuracies[-20:-10]) else 'stable'
            }

        report = {
            'summary': {
                'total_extractions': len(self.metrics['extractions']),
                'recent_extractions': len(recent_extractions),
                'avg_confidence': avg_confidence,
                'avg_processing_time': avg_processing_time
            },
            'field_performance': field_performance,
            'recommendations': self.generate_recommendations(field_performance)
        }

        return report

    def generate_recommendations(self, field_performance):
        """Generate improvement recommendations"""
        recommendations = []

        for field, perf in field_performance.items():
            if perf['avg_accuracy'] < 0.7:
                recommendations.append(f"Improve {field} extraction - accuracy below 70%")
            elif perf['trend'] == 'declining':
                recommendations.append(f"Review {field} patterns - accuracy declining")

        return recommendations
```

## Implementation Roadmap

### Phase 1: Data Collection (Weeks 1-2)

1. Collect 100+ diverse FIR documents
2. Set up annotation infrastructure
3. Create quality guidelines
4. Begin manual annotation

### Phase 2: Pattern Optimization (Weeks 3-4)

1. Analyze current extraction failures
2. Implement pattern learning system
3. Update regex patterns based on data
4. Test improved rule-based extraction

### Phase 3: OCR Enhancement (Weeks 5-6)

1. Implement enhanced preprocessing
2. Collect OCR training data
3. Fine-tune PaddleOCR for FIR documents
4. Evaluate OCR improvements

### Phase 4: NLP Fine-tuning (Weeks 7-8)

1. Prepare NER training data
2. Train custom entity recognition
3. Fine-tune summarization model
4. Integrate improved NLP components

### Phase 5: Continuous Learning (Weeks 9-10)

1. Implement feedback system
2. Set up performance monitoring
3. Create automated retraining pipeline
4. Deploy production system

## Expected Improvements

With proper training and optimization:

- **OCR Accuracy**: 85% → 95%
- **Field Extraction**: 80% → 92%
- **Processing Speed**: 5s → 2s per document
- **Overall System Accuracy**: 85% → 94%

## Monitoring & Maintenance

1. **Weekly Performance Reviews**: Track accuracy trends
2. **Monthly Model Updates**: Retrain with new data
3. **Quarterly System Audits**: Comprehensive performance analysis
4. **Continuous Data Collection**: Expand training dataset

This comprehensive training approach will significantly improve the system's accuracy and robustness for FIR document extraction.
