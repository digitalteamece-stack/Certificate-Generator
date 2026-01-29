document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('designer-container');
    const textBox = document.getElementById('text-box');
    const img = document.getElementById('template-image');

    // Tools
    const fontSizeInput = document.getElementById('font-size');
    const colorInput = document.getElementById('text-color');
    const btnBold = document.getElementById('btn-bold');
    const btnItalic = document.getElementById('btn-italic');
    const btnUpper = document.getElementById('btn-upper');
    const btnAlignLeft = document.getElementById('align-left');
    const btnAlignCenter = document.getElementById('align-center');
    const btnAlignRight = document.getElementById('align-right');
    const widthInput = document.getElementById('box-width');
    const saveBtn = document.getElementById('save-btn');

    // State
    let state = {
        x: 0,
        y: 0,
        fontSize: 30,
        color: '#000000',
        fontWeight: 'normal',
        fontStyle: 'normal',
        textTransform: 'none',
        textAlign: 'center',
        width: 300 // px
    };

    // Drag Vars
    let isDragging = false;
    let dragStartX, dragStartY;
    let initialLeft, initialTop;

    // --- Initialization ---
    function init() {
        if (typeof savedLayout !== 'undefined' && savedLayout.xPercent) {
            // Wait for image load to calculate positions
            if (img.complete) {
                loadState(savedLayout);
            } else {
                img.onload = () => loadState(savedLayout);
            }
        } else {
            updateUI(); // Default
            centerBox();
        }
        setupListeners();
    }

    function loadState(layout) {
        state.x = layout.xPercent * container.clientWidth;
        state.y = layout.yPercent * container.clientHeight;
        state.width = layout.widthPercent ? layout.widthPercent * container.clientWidth : 300;

        state.fontSize = layout.fontSize || 30;
        state.color = layout.color || '#000000';
        state.fontWeight = layout.fontWeight || 'normal';
        state.fontStyle = layout.fontStyle || 'normal';
        state.textTransform = layout.textTransform || 'none';
        state.textAlign = layout.textAlign || 'center';

        updateUI();
    }

    function updateUI() {
        // Apply to Box
        textBox.style.left = state.x + 'px';
        textBox.style.top = state.y + 'px';
        textBox.style.width = state.width + 'px';
        textBox.style.fontSize = state.fontSize + 'px';
        textBox.style.color = state.color;
        textBox.style.fontWeight = state.fontWeight;
        textBox.style.fontStyle = state.fontStyle;
        textBox.style.textTransform = state.textTransform;
        textBox.style.textAlign = state.textAlign;
        textBox.style.justifyContent = state.textAlign === 'center' ? 'center' : (state.textAlign === 'right' ? 'flex-end' : 'flex-start');

        // Update Controls
        fontSizeInput.value = state.fontSize;
        colorInput.value = state.color;
        widthInput.value = state.width;

        toggleBtn(btnBold, state.fontWeight === 'bold');
        toggleBtn(btnItalic, state.fontStyle === 'italic');
        toggleBtn(btnUpper, state.textTransform === 'uppercase');

        toggleBtn(btnAlignLeft, state.textAlign === 'left');
        toggleBtn(btnAlignCenter, state.textAlign === 'center');
        toggleBtn(btnAlignRight, state.textAlign === 'right');
    }

    function centerBox() {
        state.x = (container.clientWidth - state.width) / 2;
        state.y = (container.clientHeight - 40) / 2;
        updateUI();
    }

    function toggleBtn(btn, isActive) {
        if (isActive) btn.classList.add('active');
        else btn.classList.remove('active');
    }

    // --- Listeners ---
    function setupListeners() {
        // Dragging
        textBox.addEventListener('mousedown', startDrag);
        document.addEventListener('mousemove', drag);
        document.addEventListener('mouseup', endDrag);

        // Tools
        fontSizeInput.addEventListener('input', (e) => {
            state.fontSize = parseInt(e.target.value);
            updateUI();
        });

        colorInput.addEventListener('input', (e) => {
            state.color = e.target.value;
            updateUI();
        });

        widthInput.addEventListener('input', (e) => {
            state.width = parseInt(e.target.value);
            updateUI();
        });

        btnBold.addEventListener('click', () => {
            state.fontWeight = state.fontWeight === 'bold' ? 'normal' : 'bold';
            updateUI();
        });

        btnItalic.addEventListener('click', () => {
            state.fontStyle = state.fontStyle === 'italic' ? 'normal' : 'italic';
            updateUI();
        });

        btnUpper.addEventListener('click', () => {
            state.textTransform = state.textTransform === 'uppercase' ? 'none' : 'uppercase';
            updateUI();
        });

        btnAlignLeft.addEventListener('click', () => { state.textAlign = 'left'; updateUI(); });
        btnAlignCenter.addEventListener('click', () => { state.textAlign = 'center'; updateUI(); });
        btnAlignRight.addEventListener('click', () => { state.textAlign = 'right'; updateUI(); });
    }

    function startDrag(e) {
        isDragging = true;
        dragStartX = e.clientX;
        dragStartY = e.clientY;
        initialLeft = state.x;
        initialTop = state.y;
        e.preventDefault(); // Prevent text select
    }

    function drag(e) {
        if (!isDragging) return;
        const dx = e.clientX - dragStartX;
        const dy = e.clientY - dragStartY;

        state.x = initialLeft + dx;
        state.y = initialTop + dy;

        // Boundary Logic (Optional but good)
        // state.x = Math.max(0, Math.min(state.x, container.clientWidth - state.width));
        // state.y = Math.max(0, Math.min(state.y, container.clientHeight - 40));

        textBox.style.left = state.x + 'px';
        textBox.style.top = state.y + 'px';
    }

    function endDrag() {
        isDragging = false;
    }

    // --- Save ---
    saveBtn.addEventListener('click', () => {
        // Calculate Percentages
        const w = container.clientWidth;
        const h = container.clientHeight;

        const config = {
            xPercent: state.x / w,
            yPercent: state.y / h,
            widthPercent: state.width / w,

            fontSize: state.fontSize,
            color: state.color,
            fontWeight: state.fontWeight,
            fontStyle: state.fontStyle,
            textTransform: state.textTransform,
            textAlign: state.textAlign,

            containerWidth: w,
            containerHeight: h
        };

        fetch('/admin/save_layout', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(config)
        })
            .then(r => r.json())
            .then(d => {
                if (d.success) alert("Layout Saved!");
                else alert("Error: " + d.error);
            });
    });

    // Run
    init();
});
