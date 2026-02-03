// career_map.js - Interactive career map functionality
// Reads configuration from window.CAREER_MAP_CONFIG

(function() {
    'use strict';

    // Get configuration from global object
    const CONFIG = window.CAREER_MAP_CONFIG;
    if (!CONFIG) {
        console.error('CAREER_MAP_CONFIG not found. Ensure config script is loaded before this file.');
        return;
    }

    // Destructure config
    const {
        ROLES,
        SUMMARY_HTML,
        SUMMARY_POS,
        LAYOUT_JSON,
        PATH_STYLE,
        ARROW_STYLE,
        ANCHOR_LINE_STYLE,
        TRUE_MARKER_STYLE
    } = CONFIG;

    // Initialize map
    const map = L.map('map', { zoomControl: true }).setView([20, 0], 2);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 18
    }).addTo(map);

    const markers = [];
    let pathLine = null;
    let arrowDecorator = null;
    let summaryMarker = null;

    /**
     * Updates the career path line with directional arrows
     */
    function updatePathWithArrows() {
        const coords = markers.map(m => m.getLatLng());

        if (pathLine) map.removeLayer(pathLine);
        if (arrowDecorator) map.removeLayer(arrowDecorator);

        if (coords.length > 1) {
            pathLine = L.polyline(coords, {
                color: PATH_STYLE.color,
                weight: PATH_STYLE.weight,
                opacity: PATH_STYLE.opacity,
                lineCap: 'round',
                lineJoin: 'round'
            }).addTo(map);

            if (typeof L.polylineDecorator === 'undefined') {
                console.error('Leaflet PolylineDecorator plugin not loaded!');
                return;
            }

            arrowDecorator = L.polylineDecorator(pathLine, {
                patterns: [
                    {
                        offset: ARROW_STYLE.offset,
                        repeat: ARROW_STYLE.repeat,
                        symbol: L.Symbol.arrowHead({
                            pixelSize: ARROW_STYLE.pixel_size,
                            polygon: true,
                            pathOptions: {
                                stroke: true,
                                color: ARROW_STYLE.stroke_color,
                                weight: ARROW_STYLE.stroke_weight,
                                opacity: ARROW_STYLE.stroke_opacity,
                                fillOpacity: ARROW_STYLE.fill_opacity,
                                fillColor: ARROW_STYLE.fill_color
                            }
                        })
                    }
                ]
            }).addTo(map);
        }
    }

    /**
     * Attaches resize functionality to a marker's card
     */
    function attachResize(marker, cardId) {
        function findAndBind() {
            const card = document.getElementById(cardId);
            const handle = card?.querySelector('.resize-handle');

            if (!card || !handle) {
                return setTimeout(findAndBind, 50);
            }

            let isResizing = false;
            let startX = 0, startY = 0, startW = 0, startH = 0;

            // Remove any existing listeners to prevent duplicates
            const newHandle = handle.cloneNode(true);
            handle.parentNode.replaceChild(newHandle, handle);

            newHandle.addEventListener('mousedown', function(e) {
                isResizing = true;
                startX = e.clientX;
                startY = e.clientY;
                startW = marker._size.w;
                startH = marker._size.h;
                e.stopPropagation();
                e.preventDefault();

                document.addEventListener('mousemove', onMove);
                document.addEventListener('mouseup', onUp);
            });

            function onMove(e) {
                if (!isResizing) return;
                const deltaX = e.clientX - startX;
                const deltaY = e.clientY - startY;

                const newW = Math.max(160, Math.min(600, startW + deltaX));
                const newH = Math.max(140, Math.min(600, startH + deltaY));

                marker._size = { w: newW, h: newH };
                card.style.width = newW + 'px';
                card.style.height = newH + 'px';

                // Recreate icon with new size
                marker.setIcon(L.divIcon({
                    html: card.outerHTML,
                    className: "",
                    iconSize: [newW, newH],
                    iconAnchor: [newW / 2, newH / 2]
                }));

                // Re-attach resize handler to new DOM element
                setTimeout(() => attachResize(marker, cardId), 0);
            }

            function onUp() {
                isResizing = false;
                document.removeEventListener('mousemove', onMove);
                document.removeEventListener('mouseup', onUp);
                saveLayout();
            }
        }

        findAndBind();
    }

    /**
     * Saves current layout to localStorage
     */
    function saveLayout() {
        const layout = {
            roles: ROLES.map((r, i) => {
                const m = markers[i];
                const pos = m.getLatLng();
                return {
                    role: r.role,
                    company: r.company,
                    years: r.years,
                    notes: r.notes,
                    group: r.group,
                    lat: pos.lat,
                    lng: pos.lng,
                    trueLat: r.trueLat,
                    trueLng: r.trueLng,
                    size: m._size
                };
            }),
            summaryPos: summaryMarker.getLatLng(),
            summarySize: summaryMarker._size
        };
        localStorage.setItem('careerMapLayout', JSON.stringify(layout));
    }

    /**
     * Creates HTML for a role card
     */
    function createRoleCardHTML(role, index, size) {
        const isFirst = index === 0;
        const isLast = index === ROLES.length - 1;
        const cardClass = isFirst ? 'role-card first-role' : isLast ? 'role-card last-role' : 'role-card';
        const cardId = 'role-card-' + index;
        const seniorityStyle = role.seniorityStyle || {};

        return `
            <div class="${cardClass}" id="${cardId}" style="width:${size.w}px;height:${size.h}px;
                --border-color: ${seniorityStyle.border_color || '#e6e9ef'};
                --border-width: ${seniorityStyle.border_width || '2px'};
                --shadow: ${seniorityStyle.shadow || '0 3px 12px rgba(0,0,0,0.15)'};">
                <div class="resize-handle"></div>
                <div class="banner" style="background:${role.style.color}">${role.role}</div>
                <div class="sub-banner" style="--opaque-color:${role.style.opaque}">
                    <span class="company">${role.company}</span>
                    <div class="date-seniority-row">
                        <span class="years">${role.years}</span>
                        <span class="seniority">${role.seniority}</span>
                    </div>
                </div>
                <div class="achievements">${role.notes}</div>
            </div>
        `;
    }

    /**
     * Creates HTML for the summary card
     */
    function createSummaryCardHTML(cardId, size) {
        return `
            <div class="summary-card" id="${cardId}" style="width:${size.w}px;height:${size.h}px;">
                <div class="resize-handle"></div>
                <div class="banner">Professional Summary</div>
                <div class="content">${SUMMARY_HTML}</div>
            </div>
        `;
    }

    /**
     * Creates role markers on the map
     */
    function createRoleMarkers() {
        ROLES.forEach((role, i) => {
            const size = role.size || { w: 240, h: 200 };
            const cardId = 'role-card-' + i;
            const iconHTML = createRoleCardHTML(role, i, size);

            const marker = L.marker([role.lat, role.lng], {
                icon: L.divIcon({
                    html: iconHTML,
                    className: "",
                    iconSize: [size.w, size.h],
                    iconAnchor: [size.w / 2, size.h / 2]
                }),
                draggable: true
            }).addTo(map);

            marker._cardId = cardId;
            marker._trueLat = role.trueLat;
            marker._trueLng = role.trueLng;
            marker._size = { w: size.w, h: size.h };

            // Anchor line to true location
            marker._anchorLine = L.polyline([
                [marker._trueLat, marker._trueLng],
                [role.lat, role.lng]
            ], {
                color: ANCHOR_LINE_STYLE.color,
                weight: ANCHOR_LINE_STYLE.weight,
                opacity: ANCHOR_LINE_STYLE.opacity
            }).addTo(map);

            // True location marker
            L.circleMarker([marker._trueLat, marker._trueLng], {
                radius: TRUE_MARKER_STYLE.radius,
                color: TRUE_MARKER_STYLE.color,
                fillColor: TRUE_MARKER_STYLE.color,
                fillOpacity: 1,
                weight: 2,
                opacity: 0.8
            }).addTo(map);

            marker.on('drag', () => {
                const pos = marker.getLatLng();
                marker._anchorLine.setLatLngs([[marker._trueLat, marker._trueLng], [pos.lat, pos.lng]]);
                updatePathWithArrows();
            });

            marker.on('dragend', () => saveLayout());

            attachResize(marker, cardId);
            markers.push(marker);
        });
    }

    /**
     * Creates the summary marker on the map
     */
    function createSummaryMarker() {
        const summarySize = { w: 300, h: 240 };
        const summaryCardId = 'summary-card';
        const summaryIconHTML = createSummaryCardHTML(summaryCardId, summarySize);

        const summaryIcon = L.divIcon({
            html: summaryIconHTML,
            className: "",
            iconSize: [summarySize.w, summarySize.h],
            iconAnchor: [summarySize.w / 2, summarySize.h / 2]
        });

        summaryMarker = L.marker([SUMMARY_POS.lat, SUMMARY_POS.lng], {
            icon: summaryIcon,
            draggable: true
        }).addTo(map);

        summaryMarker._cardId = summaryCardId;
        summaryMarker._size = { w: summarySize.w, h: summarySize.h };

        attachResize(summaryMarker, summaryCardId);
        summaryMarker.on('dragend', () => saveLayout());
    }

    /**
     * Restores layout from localStorage
     */
    function restoreLayout() {
        const saved = localStorage.getItem('careerMapLayout');
        if (!saved) return;

        try {
            const layout = JSON.parse(saved);

            layout.roles.forEach((savedRole, i) => {
                if (markers[i]) {
                    // Restore position
                    markers[i].setLatLng([savedRole.lat, savedRole.lng]);

                    // Restore size if available
                    if (savedRole.size) {
                        markers[i]._size = savedRole.size;

                        const card = document.getElementById(markers[i]._cardId);
                        if (card) {
                            card.style.width = savedRole.size.w + 'px';
                            card.style.height = savedRole.size.h + 'px';

                            markers[i].setIcon(L.divIcon({
                                html: card.outerHTML,
                                className: "",
                                iconSize: [savedRole.size.w, savedRole.size.h],
                                iconAnchor: [savedRole.size.w / 2, savedRole.size.h / 2]
                            }));

                            setTimeout(() => attachResize(markers[i], markers[i]._cardId), 0);
                        }
                    }

                    // Update anchor line
                    if (markers[i]._anchorLine) {
                        markers[i]._anchorLine.setLatLngs([
                            [savedRole.trueLat || markers[i]._trueLat, savedRole.trueLng || markers[i]._trueLng],
                            [savedRole.lat, savedRole.lng]
                        ]);
                    }
                }
            });

            // Restore summary position
            if (layout.summaryPos) {
                summaryMarker.setLatLng([layout.summaryPos.lat, layout.summaryPos.lng]);
            }

            // Restore summary size
            if (layout.summarySize) {
                summaryMarker._size = layout.summarySize;
                const summaryCard = document.getElementById(summaryMarker._cardId);
                if (summaryCard) {
                    summaryCard.style.width = layout.summarySize.w + 'px';
                    summaryCard.style.height = layout.summarySize.h + 'px';

                    const newSummaryIconHTML = createSummaryCardHTML(summaryMarker._cardId, layout.summarySize);
                    summaryMarker.setIcon(L.divIcon({
                        html: newSummaryIconHTML,
                        className: "",
                        iconSize: [layout.summarySize.w, layout.summarySize.h],
                        iconAnchor: [layout.summarySize.w / 2, layout.summarySize.h / 2]
                    }));

                    setTimeout(() => attachResize(summaryMarker, summaryMarker._cardId), 0);
                }
            }

            updatePathWithArrows();
        } catch (e) {
            console.error('Failed to restore layout:', e);
            localStorage.removeItem('careerMapLayout');
        }
    }

    /**
     * Sets up toolbar button handlers
     */
    function setupToolbar() {
        // Reset button
        document.getElementById('resetBtn').addEventListener('click', () => {
            if (confirm('Reset all positions to geographic defaults?')) {
                localStorage.removeItem('careerMapLayout');
                location.reload();
            }
        });

        // Save button
        document.getElementById('saveBtn').addEventListener('click', () => {
            const layout = localStorage.getItem('careerMapLayout');
            if (!layout) {
                alert('No layout changes to save yet. Move or resize items first.');
                return;
            }

            const blob = new Blob([layout], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = LAYOUT_JSON;
            a.click();
            URL.revokeObjectURL(url);
            alert('Layout saved to ' + LAYOUT_JSON);
        });
    }

    /**
     * Initialize the career map
     */
    function init() {
        createRoleMarkers();
        createSummaryMarker();
        updatePathWithArrows();
        setupToolbar();

        // Restore layout after DOM is ready
        window.addEventListener('DOMContentLoaded', restoreLayout);
    }

    // Start initialization
    init();

})();
