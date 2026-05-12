/* Rocky Point Raiders MC - Enrollment Form */
(function () {
    'use strict';

    // ===== ACCORDION =====
    const items = document.querySelectorAll('.accordion-item');

    function openSection(item) {
        items.forEach(i => i.classList.remove('is-open'));
        item.classList.add('is-open');
        // Notificar a otros módulos
        item.dispatchEvent(new CustomEvent('section:opened', { bubbles: true }));
        updateProgress();
    }

    items.forEach((item) => {
        const head = item.querySelector('.accordion-head');
        head.addEventListener('click', (e) => {
            e.preventDefault();
            const wasOpen = item.classList.contains('is-open');
            if (wasOpen) {
                item.classList.remove('is-open');
            } else {
                openSection(item);
            }
        });
    });

    // Abrir sección inicial
    if (location.hash) {
        const target = document.querySelector(location.hash);
        if (target && target.classList.contains('accordion-item')) {
            openSection(target);
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    } else {
        const firstError = document.querySelector('.accordion-item.has-error');
        if (firstError) {
            openSection(firstError);
            firstError.scrollIntoView({ behavior: 'smooth' });
        } else {
            items[0]?.classList.add('is-open');
        }
    }

    // ===== CAMPOS CONDICIONALES (Salud) =====
    const conditionalPairs = [
        ['id_salud-es_alergico',         'salud-alergias_detalle'],
        ['id_salud-padecimiento_fisico', 'salud-padecimiento_detalle'],
        ['id_salud-bajo_tratamiento',    'salud-tratamiento_detalle'],
        ['id_salud-toma_medicamentos',   'salud-medicamentos_suministro'],
        ['id_salud-seguro_medico',       'salud-seguro_detalle'],
    ];
    conditionalPairs.forEach(([triggerId, detailName]) => {
        const trigger = document.getElementById(triggerId);
        if (!trigger) return;
        const detailWrap = document.querySelector(`[data-conditional="${detailName}"]`);
        if (!detailWrap) return;
        const update = () => {
            if (trigger.value === 'si') detailWrap.classList.add('show');
            else detailWrap.classList.remove('show');
        };
        trigger.addEventListener('change', update);
        update();
    });

    // ===== FILE DROPZONES =====
    document.querySelectorAll('.file-dropzone').forEach((dz) => {
        const input = dz.querySelector('input[type="file"]');
        const nameEl = dz.querySelector('.file-name');
        if (!input) return;

        // Si el archivo ya estaba cargado (rerender) mostrar marca visual
        if (input.files && input.files.length > 0) {
            dz.classList.add('has-file');
            if (nameEl) nameEl.textContent = input.files[0].name;
        }

        input.addEventListener('change', () => {
            if (input.files && input.files.length > 0) {
                const f = input.files[0];
                if (f.size > 5 * 1024 * 1024) {
                    alert(`"${f.name}" excede el tamaño máximo permitido (5 MB).`);
                    input.value = '';
                    dz.classList.remove('has-file');
                    if (nameEl) nameEl.textContent = '';
                    return;
                }
                const allowedExt = /\.(pdf|jpe?g|png)$/i;
                if (!allowedExt.test(f.name)) {
                    alert('Tipo de archivo no permitido. Usa PDF, JPG o PNG.');
                    input.value = '';
                    dz.classList.remove('has-file');
                    if (nameEl) nameEl.textContent = '';
                    return;
                }
                dz.classList.add('has-file');
                if (nameEl) nameEl.textContent = f.name;
            } else {
                dz.classList.remove('has-file');
                if (nameEl) nameEl.textContent = '';
            }
            updateProgress();
        });

        ['dragover', 'dragenter'].forEach(ev => {
            dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add('dragover'); });
        });
        ['dragleave', 'drop'].forEach(ev => {
            dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove('dragover'); });
        });
        dz.addEventListener('drop', (e) => {
            if (e.dataTransfer.files.length > 0) {
                input.files = e.dataTransfer.files;
                input.dispatchEvent(new Event('change'));
            }
        });
    });

    // ===== SIGNATURE CANVAS =====
    const canvas = document.getElementById('signature-canvas');
    const firmaInput = document.getElementById('id_firma-firma_data');
    const clearBtn = document.getElementById('signature-clear');
    const sigMsg = document.getElementById('signature-empty-msg');

    if (canvas && firmaInput) {
        const ctx = canvas.getContext('2d');
        let drawing = false;
        let hasSigned = false;
        let initialized = false;

        // Almacenar trazos como arrays de puntos en lugar de depender SOLO del canvas
        // Esto permite redibujar después de un resize sin perder la firma
        const strokes = [];
        let currentStroke = null;

        const initCanvas = () => {
            const rect = canvas.getBoundingClientRect();
            // Si el canvas está oculto (acordeón cerrado), no inicializar todavía
            if (rect.width === 0 || rect.height === 0) return false;

            const ratio = window.devicePixelRatio || 1;
            const w = Math.max(rect.width, 300);
            const h = Math.max(rect.height, 180);
            canvas.width = w * ratio;
            canvas.height = h * ratio;
            canvas.style.height = h + 'px';
            ctx.setTransform(1, 0, 0, 1, 0, 0); // reset
            ctx.scale(ratio, ratio);
            ctx.lineWidth = 2.5;
            ctx.strokeStyle = '#0D0D0D';
            ctx.lineCap = 'round';
            ctx.lineJoin = 'round';
            ctx.fillStyle = '#F5F5F5';
            ctx.fillRect(0, 0, w, h);

            // Redibujar trazos guardados
            redraw();
            initialized = true;
            return true;
        };

        const redraw = () => {
            // Limpiar fondo
            const rect = canvas.getBoundingClientRect();
            ctx.fillStyle = '#F5F5F5';
            ctx.fillRect(0, 0, rect.width || canvas.width, rect.height || canvas.height);
            ctx.strokeStyle = '#0D0D0D';
            ctx.lineWidth = 2.5;
            ctx.lineCap = 'round';
            ctx.lineJoin = 'round';

            strokes.forEach(stroke => {
                if (stroke.length < 2) return;
                ctx.beginPath();
                ctx.moveTo(stroke[0].x, stroke[0].y);
                for (let i = 1; i < stroke.length; i++) {
                    ctx.lineTo(stroke[i].x, stroke[i].y);
                }
                ctx.stroke();
            });
        };

        const saveSignature = () => {
            if (strokes.length === 0) {
                firmaInput.value = '';
                return;
            }
            try {
                firmaInput.value = canvas.toDataURL('image/png');
            } catch (e) {
                console.error('Error guardando firma:', e);
            }
        };

        const getPos = (e) => {
            const rect = canvas.getBoundingClientRect();
            const isTouch = e.touches && e.touches.length;
            const clientX = isTouch ? e.touches[0].clientX : e.clientX;
            const clientY = isTouch ? e.touches[0].clientY : e.clientY;
            return { x: clientX - rect.left, y: clientY - rect.top };
        };

        const start = (e) => {
            if (!initialized) {
                if (!initCanvas()) return;
            }
            e.preventDefault();
            drawing = true;
            const pos = getPos(e);
            currentStroke = [pos];
            ctx.beginPath();
            ctx.moveTo(pos.x, pos.y);
        };
        const move = (e) => {
            if (!drawing) return;
            e.preventDefault();
            const pos = getPos(e);
            currentStroke.push(pos);
            ctx.lineTo(pos.x, pos.y);
            ctx.stroke();
            if (!hasSigned) {
                hasSigned = true;
                sigMsg?.classList.add('has-signed');
                if (sigMsg) sigMsg.textContent = '✓ Firma registrada';
                updateProgress();
            }
        };
        const end = (e) => {
            if (!drawing) return;
            e.preventDefault();
            drawing = false;
            if (currentStroke && currentStroke.length > 1) {
                strokes.push(currentStroke);
            }
            currentStroke = null;
            saveSignature();
        };

        canvas.addEventListener('mousedown', start);
        canvas.addEventListener('mousemove', move);
        canvas.addEventListener('mouseup', end);
        canvas.addEventListener('mouseleave', end);
        canvas.addEventListener('touchstart', start, { passive: false });
        canvas.addEventListener('touchmove', move, { passive: false });
        canvas.addEventListener('touchend', end, { passive: false });

        clearBtn?.addEventListener('click', (e) => {
            e.preventDefault();
            strokes.length = 0;
            currentStroke = null;
            initCanvas(); // limpia y re-inicializa
            firmaInput.value = '';
            hasSigned = false;
            sigMsg?.classList.remove('has-signed');
            if (sigMsg) sigMsg.textContent = 'Aún no has firmado';
            updateProgress();
        });

        // Inicializar cuando la sección 9 se abra (porque al inicio puede estar oculta)
        const sigSection = document.querySelector('[data-section="9"]');
        if (sigSection) {
            sigSection.addEventListener('section:opened', () => {
                setTimeout(initCanvas, 50); // dar tiempo a la animación
            });
            // Si ya está abierta al cargar, inicializar
            if (sigSection.classList.contains('is-open')) {
                setTimeout(initCanvas, 100);
            }
        }

        // Resize del window también
        window.addEventListener('resize', () => {
            if (initialized) initCanvas();
        });
    }

    // ===== PROGRESO =====
    function updateProgress() {
        const sections = document.querySelectorAll('.accordion-item');
        let complete = 0;
        sections.forEach(sec => {
            const requiredFields = sec.querySelectorAll('[data-required="true"]');
            if (requiredFields.length === 0) {
                sec.classList.add('is-complete');
                complete++;
                return;
            }
            let allFilled = true;
            requiredFields.forEach(f => {
                if (f.type === 'checkbox') {
                    if (!f.checked) allFilled = false;
                } else if (f.type === 'file') {
                    // un archivo está OK si:
                    //  - hay un file recién cargado, O
                    //  - ya hay uno guardado en sesión (has-saved en su dropzone)
                    const hasFile = f.files && f.files.length > 0;
                    const hasSaved = f.closest('.file-dropzone')?.dataset.hasSaved === 'true';
                    if (!hasFile && !hasSaved) allFilled = false;
                } else if (f.type === 'hidden') {
                    if (!f.value || f.value.length < 100) allFilled = false;
                } else {
                    if (!f.value || !f.value.trim()) allFilled = false;
                }
            });
            if (allFilled) {
                sec.classList.add('is-complete');
                complete++;
            } else {
                sec.classList.remove('is-complete');
            }
        });
        const total = sections.length || 1;
        const pct = Math.round((complete / total) * 100);
        const fill = document.querySelector('.progress-fill');
        const label = document.querySelector('.progress-label strong');
        if (fill) fill.style.width = pct + '%';
        if (label) label.textContent = `${complete} / ${total}`;
    }

    document.querySelectorAll('.enrollment-form input, .enrollment-form select, .enrollment-form textarea')
        .forEach(el => {
            el.addEventListener('input', updateProgress);
            el.addEventListener('change', updateProgress);
        });
    updateProgress();

    // ===== VALIDACIÓN ANTES DE ENVIAR =====
    const form = document.querySelector('.enrollment-form');
    form?.addEventListener('submit', (e) => {
        if (firmaInput && (!firmaInput.value || firmaInput.value.length < 100)) {
            e.preventDefault();
            alert('Debes firmar antes de enviar la inscripción.');
            const sigItem = document.querySelector('[data-section="9"]');
            if (sigItem) {
                openSection(sigItem);
                sigItem.scrollIntoView({ behavior: 'smooth' });
            }
            return false;
        }
        // Verificar que todos los archivos requeridos estén presentes
        const missingFiles = [];
        document.querySelectorAll('input[type="file"][required]').forEach(inp => {
            const hasFile = inp.files && inp.files.length > 0;
            const hasSaved = inp.closest('.file-dropzone')?.dataset.hasSaved === 'true';
            if (!hasFile && !hasSaved) {
                const label = inp.closest('.field-group')?.querySelector('label')?.textContent.trim() || inp.name;
                missingFiles.push(label.replace('*', '').trim());
            }
        });
        if (missingFiles.length > 0) {
            e.preventDefault();
            alert('Faltan archivos obligatorios:\n• ' + missingFiles.join('\n• '));
            const docsItem = document.querySelector('[data-section="7"]');
            if (docsItem) {
                openSection(docsItem);
                docsItem.scrollIntoView({ behavior: 'smooth' });
            }
            return false;
        }
    });
})();
