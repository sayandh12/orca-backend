/**
 * Image Upload Helper with WebP Support
 * Enhances file input fields with validation and preview functionality
 */

class ImageUploadHelper {
    constructor() {
        this.allowedExtensions = ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'svg'];
        this.allowedMimeTypes = [
            'image/jpeg',
            'image/jpg',
            'image/png',
            'image/gif',
            'image/bmp',
            'image/webp',
            'image/svg+xml'
        ];
        this.maxFileSize = 2 * 1024 * 1024; // 2MB for all images
        this.init();
    }

    init() {
        // Initialize all image upload inputs
        document.addEventListener('DOMContentLoaded', () => {
            this.setupImageInputs();
            this.setupDragAndDrop();
        });
    }

    setupImageInputs() {
        const imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');

        imageInputs.forEach(input => {
            // Add change event listener for validation
            input.addEventListener('change', (e) => {
                this.validateFile(e.target);
            });

            // Add visual feedback
            this.enhanceFileInput(input);
        });
    }

    validateFile(input) {
        const file = input.files[0];
        if (!file) return true;

        const customMaxSize = input.getAttribute('data-max-size');
        const maxSize = customMaxSize ? parseInt(customMaxSize, 10) : this.maxFileSize;

        // Check file size
        if (file.size > maxSize) {
            this.showError(input, `File size must be less than ${maxSize / (1024 * 1024)}MB`);
            input.value = '';
            return false;
        }

        // Check file extension
        const extension = file.name.split('.').pop().toLowerCase();
        if (!this.allowedExtensions.includes(extension)) {
            this.showError(input, `Unsupported file format. Allowed: ${this.allowedExtensions.join(', ')}`);
            input.value = '';
            return false;
        }

        // Check MIME type
        if (!this.allowedMimeTypes.includes(file.type)) {
            this.showError(input, 'Invalid image file. Please select a valid image.');
            input.value = '';
            return false;
        }

        // Show preview if possible
        this.showPreview(input, file);
        this.clearError(input);
        return true;
    }

    showPreview(input, file) {
        // Only show preview for actual images (not SVG for security)
        if (file.type.startsWith('image/') && file.type !== 'image/svg+xml') {
            const reader = new FileReader();
            reader.onload = (e) => {
                this.createPreview(input, e.target.result, file.name);
            };
            reader.readAsDataURL(file);
        } else {
            this.createPreview(input, null, file.name);
        }
    }

    createPreview(input, imageSrc, fileName) {
        // Remove existing preview
        const existingPreview = input.parentNode.querySelector('.image-preview');
        if (existingPreview) {
            existingPreview.remove();
        }

        // Create new preview
        const preview = document.createElement('div');
        preview.className = 'image-preview mt-2 p-2 border rounded';

        if (imageSrc) {
            preview.innerHTML = `
                <div class="d-flex align-items-center">
                    <img src="${imageSrc}" alt="Preview" style="width: 60px; height: 60px; object-fit: cover; border-radius: 4px;">
                    <div class="ms-2">
                        <div class="fw-medium">${fileName}</div>
                        <small class="text-muted">Ready to upload</small>
                    </div>
                    <button type="button" class="btn btn-sm btn-outline-danger ms-auto" onclick="this.parentNode.parentNode.remove(); this.parentNode.parentNode.parentNode.querySelector('input[type=file]').value = '';">
                        <em class="icon ni ni-cross"></em>
                    </button>
                </div>
            `;
        } else {
            preview.innerHTML = `
                <div class="d-flex align-items-center">
                    <div class="bg-light p-2 rounded">
                        <em class="icon ni ni-img text-muted" style="font-size: 24px;"></em>
                    </div>
                    <div class="ms-2">
                        <div class="fw-medium">${fileName}</div>
                        <small class="text-muted">Ready to upload</small>
                    </div>
                    <button type="button" class="btn btn-sm btn-outline-danger ms-auto" onclick="this.parentNode.parentNode.remove(); this.parentNode.parentNode.parentNode.querySelector('input[type=file]').value = '';">
                        <em class="icon ni ni-cross"></em>
                    </button>
                </div>
            `;
        }

        input.parentNode.appendChild(preview);
    }

    showError(input, message) {
        this.clearError(input);

        const errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback d-block mt-1';
        errorDiv.textContent = message;
        errorDiv.setAttribute('data-error', 'true');

        input.parentNode.appendChild(errorDiv);
        input.classList.add('is-invalid');
    }

    clearError(input) {
        const errorDiv = input.parentNode.querySelector('[data-error="true"]');
        if (errorDiv) {
            errorDiv.remove();
        }
        input.classList.remove('is-invalid');
    }

    enhanceFileInput(input) {
        // Add helpful attributes
        input.setAttribute('data-enhanced', 'true');

        // Update accept attribute to be more specific
        input.setAttribute('accept', 'image/jpeg,image/jpg,image/png,image/gif,image/bmp,image/webp,image/svg+xml,.jpg,.jpeg,.png,.gif,.bmp,.webp,.svg');
    }

    setupDragAndDrop() {
        const fileInputs = document.querySelectorAll('input[type="file"][accept*="image"]');

        fileInputs.forEach(input => {
            const wrapper = input.closest('.form-file') || input.parentNode;

            // Add drag and drop styling
            wrapper.addEventListener('dragover', (e) => {
                e.preventDefault();
                wrapper.classList.add('drag-over');
            });

            wrapper.addEventListener('dragleave', (e) => {
                e.preventDefault();
                wrapper.classList.remove('drag-over');
            });

            wrapper.addEventListener('drop', (e) => {
                e.preventDefault();
                wrapper.classList.remove('drag-over');

                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    input.files = files;
                    this.validateFile(input);
                }
            });
        });
    }

    // Static method to get WebP support info
    static checkWebPSupport() {
        return new Promise((resolve) => {
            const webP = new Image();
            webP.onload = webP.onerror = () => {
                resolve(webP.height === 2);
            };
            webP.src = 'data:image/webp;base64,UklGRjoAAABXRUJQVlA4IC4AAACyAgCdASoCAAIALmk0mk0iIiIiIgBoSygABc6WWgAA/veff/0PP8bA//LwYAAA';
        });
    }
}

// Initialize the helper
const imageUploadHelper = new ImageUploadHelper();

// Add CSS for drag and drop styling
const style = document.createElement('style');
style.textContent = `
    .drag-over {
        border-color: #007bff !important;
        background-color: rgba(0, 123, 255, 0.1) !important;
    }
    
    .image-preview {
        animation: fadeIn 0.3s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
    }
`;
document.head.appendChild(style);

// Export for use in other scripts
window.ImageUploadHelper = ImageUploadHelper;