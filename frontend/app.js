document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const previewArea = document.getElementById('preview-area');
    const imagePreview = document.getElementById('image-preview');
    const fileName = document.getElementById('file-name');
    const resetBtn = document.getElementById('reset-btn');
    const verifyBtn = document.getElementById('verify-btn');
    const storeBtn = document.getElementById('store-btn');
    
    // Result elements
    const loadingSpinner = document.getElementById('loading-spinner');
    const resultArea = document.getElementById('result-area');
    const statusBadge = document.getElementById('status-badge');
    const statusIcon = document.getElementById('status-icon');
    const statusText = document.getElementById('status-text');
    const resultReason = document.getElementById('result-reason');
    const docHash = document.getElementById('doc-hash');

    let currentFile = null;
    const API_URL = 'http://127.0.0.1:8000';

    // Click to upload
    dropZone.addEventListener('click', () => {
        fileInput.click();
    });

    // Drag and drop events
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
    });

    dropZone.addEventListener('drop', handleDrop, false);
    fileInput.addEventListener('change', handleFileSelect, false);

    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    }

    function handleFileSelect(e) {
        const files = e.target.files;
        handleFiles(files);
    }

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            
            // Only accept images or PDFs
            const isPdf = file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf');
            if (!file.type.startsWith('image/') && !isPdf) {
                alert('Please upload an image file (PNG, JPG, etc.) or a PDF document.');
                return;
            }

            currentFile = file;
            
            // Handle preview
            fileName.textContent = file.name;
            const isPdfForPreview = file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf');
            if (isPdfForPreview) {
                // Show a generic PDF icon for PDFs instead of trying to render them
                imagePreview.src = 'https://upload.wikimedia.org/wikipedia/commons/8/87/PDF_file_icon.svg';
                imagePreview.style.maxWidth = '150px';
                imagePreview.style.margin = '0 auto';
                
                // Toggle UI immediately
                dropZone.classList.add('hidden');
                previewArea.classList.remove('hidden');
                resultArea.classList.add('hidden');
                
                // Enable buttons
                verifyBtn.disabled = false;
                storeBtn.disabled = false;
            } else {
                // Reset styling for images
                imagePreview.style.maxWidth = '100%';
                
                const reader = new FileReader();
                reader.onload = (e) => {
                    imagePreview.src = e.target.result;
                    
                    // Toggle UI
                    dropZone.classList.add('hidden');
                    previewArea.classList.remove('hidden');
                    resultArea.classList.add('hidden');
                    
                    // Enable buttons
                    verifyBtn.disabled = false;
                    storeBtn.disabled = false;
                }
                reader.readAsDataURL(file);
            }
        }
    }

    resetBtn.addEventListener('click', () => {
        currentFile = null;
        fileInput.value = '';
        dropZone.classList.remove('hidden');
        previewArea.classList.add('hidden');
        resultArea.classList.add('hidden');
        verifyBtn.disabled = true;
        storeBtn.disabled = true;
    });

    // Verify API Call
    verifyBtn.addEventListener('click', async () => {
        if (!currentFile) return;

        // Reset UI
        verifyBtn.disabled = true;
        storeBtn.disabled = true;
        resultArea.classList.add('hidden');
        loadingSpinner.classList.remove('hidden');

        const formData = new FormData();
        formData.append('file', currentFile);

        try {
            const response = await fetch(`${API_URL}/verify`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error('Network response was not ok');
            
            const data = await response.json();
            displayResult(data);
        } catch (error) {
            console.error('Error verifying:', error);
            alert('Failed to verify document. Please check if backend is running on port 8000.');
            resetUI();
        }
    });

    // Store API Call
    storeBtn.addEventListener('click', async () => {
        if (!currentFile) return;

        storeBtn.disabled = true;
        verifyBtn.disabled = true;
        
        // Change text to show loading roughly
        const oldText = storeBtn.innerHTML;
        storeBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Registering...';

        const formData = new FormData();
        formData.append('file', currentFile);

        try {
            const response = await fetch(`${API_URL}/store`, {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            alert(data.message || 'Stored successfully!');
            
        } catch (error) {
            console.error('Error storing:', error);
            alert('Failed to store document. Check if backend is running.');
        } finally {
            storeBtn.innerHTML = oldText;
            verifyBtn.disabled = false;
            storeBtn.disabled = false;
        }
    });

    function displayResult(data) {
        loadingSpinner.classList.add('hidden');
        resultArea.classList.remove('hidden');
        
        // Update hash
        docHash.textContent = data.hash;
        
        // Update Reason
        resultReason.textContent = data.reason;

        // Reset classes
        statusBadge.className = 'status-badge';
        
        // Status specifics
        if (data.status === 'Tampered') {
            statusBadge.classList.add('status-tampered');
            statusIcon.className = 'fa-solid fa-triangle-exclamation';
            statusText.textContent = 'Tampered / Forged';
        } 
        else if (data.status === 'Original and Verified') {
            statusBadge.classList.add('status-verified');
            statusIcon.className = 'fa-solid fa-circle-check';
            statusText.textContent = 'Original & Verified';
        }
        else if (data.status === 'Original but not verified') {
            statusBadge.classList.add('status-unverified');
            statusIcon.className = 'fa-solid fa-circle-exclamation';
            statusText.textContent = 'Unverified Original';
        }

        // Re-enable validation button
        verifyBtn.disabled = false;
        storeBtn.disabled = false;
    }

    function resetUI() {
        loadingSpinner.classList.add('hidden');
        verifyBtn.disabled = false;
        storeBtn.disabled = false;
    }
});
