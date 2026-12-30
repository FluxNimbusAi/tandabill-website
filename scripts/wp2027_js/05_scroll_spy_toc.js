/**
 * Wave DM-10: Scroll-Spy Table of Contents for $TANDA Whitepaper v3.5
 * Implements IntersectionObserver-based active section tracking with passive scroll progress bar.
 * Spec Sections 3.2 & 3.4 : Responsive Two-Column Shell + Formula Callout Cards
 */

function initScrollSpyToc() {
  'use strict';

  // Configuration from spec
  const INTERSECTION_ROOT_MARGIN = '-96px 0px -65% 0px';
  const PROGRESS_UPDATE_THROTTLE_MS = 120;
  
  // DOM elements (will be populated on init)
  let sidebarTocLinks = [];
  let mobileTocDetails = null;
  let progressFillElement = null;
  let currentActiveSection = null;
  
  /**
   * Initialize scroll spy TOC system
   */
  
function setupTocLensAwareNavigation() {
    const tocLinks = document.querySelectorAll('.wp35-sidebar .wp35-toc-list a[href^="#"], .wp35-mobile-toc .wp35-toc-list a[href^="#"]');
    tocLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            var targetId = link.getAttribute('href').substring(1);
            var target = document.getElementById(targetId);
            if (!target) return;

            // Check if target is hidden by active reader lens
            var main = document.querySelector('main');
            if (main && main.getAttribute('data-reader-lens') && main.getAttribute('data-reader-lens') !== 'all') {
                var cur = target;
                var isHidden = false;
                while (cur && cur !== document.body) {
                    if (window.getComputedStyle && window.getComputedStyle(cur).display === 'none') {
                        isHidden = true;
                        break;
                    }
                    if (target.getClientRects && target.getClientRects().length === 0) {
                        isHidden = true;
                        break;
                    }
                    cur = cur.parentElement;
                }
                if (isHidden) {
                    // Switch to 'all' lens before scrolling
                    if (typeof applyReaderLens === 'function') {
                        applyReaderLens('all');
                    }
                }
            }

            openAncestorDetails(target);
            e.preventDefault();

            if (targetId === 'wp35-cite-drawer') {
                openCiteDrawer();
                return;
            }

            if (window.history && window.history.pushState) {
                window.history.pushState(null, '', window.location.search + '#' + targetId);
            }

            var mobileTocDetails = document.querySelector('details.wp35-mobile-toc');
            if (mobileTocDetails && mobileTocDetails.open) {
                mobileTocDetails.removeAttribute('open');
            }

            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    });
}

function initialize() {
    setupTocLensAwareNavigation();
    // Guard against missing DOM APIs in Node VM mocks
    if (!document || !document.documentElement) {
      console.warn('ScrollSpy: document or documentElement not available');
      return;
    }
    
    // Find all TOC links in sidebar and mobile drawer
    const tocSelectors = [
      '.wp35-sidebar .wp35-toc-list a[href^="#"]',
      '.wp35-mobile-toc .wp35-toc-list a[href^="#"]'
    ];
    
    sidebarTocLinks = [];
    tocSelectors.forEach(selector => {
      const links = document.querySelectorAll(selector);
      links.forEach(link => {
        sidebarTocLinks.push({
          element: link,
          targetId: link.getAttribute('href').substring(1),
          section: null // Will be populated below
        });
      });
    });
    
    // Map each link to its corresponding section element
    sidebarTocLinks.forEach(item => {
      const section = document.getElementById(item.targetId);
      if (section) {
        item.section = section;
      } else {
        console.warn(`ScrollSpy: Target section #${item.targetId} not found`);
      }
    });
    
    // Get mobile TOC details element for auto-close behavior
    mobileTocDetails = document.querySelector('.wp35-mobile-toc');
    
    // Get progress fill element
    progressFillElement = document.querySelector('.wp35-progress-fill');
    
    // Set up IntersectionObserver for active section tracking
    setupIntersectionObserver();
    
    // Set up passive scroll listener for progress bar
    setupScrollProgressListener();
    
    // Force first ToC link active when at top of page
    if (window.scrollY <= 8 && sidebarTocLinks.length > 0) {
      sidebarTocLinks.forEach(item => {
        item.element.removeAttribute('aria-current');
      });
      sidebarTocLinks[0].element.setAttribute('aria-current', 'true');
    }
    
    // Set up mobile TOC auto-close on anchor tap
    setupMobileTocAutoClose();
  }
  
  /**
   * IntersectionObserver callback: update active TOC link when section enters viewport
   */
  let lastCenteredSection = null;
  function handleIntersection(entries) {
    if (window.scrollY <= 8) {
      sidebarTocLinks.forEach(item => {
        item.element.removeAttribute('aria-current');
      });
      if (sidebarTocLinks.length > 0) {
        sidebarTocLinks[0].element.setAttribute('aria-current', 'true');
      }
      return;
    }
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const sectionId = entry.target.id;
        
        // Update aria-current on matching links
        sidebarTocLinks.forEach(item => {
          if (item.targetId === sectionId) {
            item.element.setAttribute('aria-current', 'true');
            currentActiveSection = sectionId;
            if (lastCenteredSection !== sectionId) {
              const sb = item.element.closest && item.element.closest('.wp35-sidebar');
              if (sb && window.innerWidth >= 1024 && sb.scrollHeight > sb.clientHeight) {
                const itemRect = item.element.getBoundingClientRect();
                const sbRect = sb.getBoundingClientRect();
                const targetScroll = sb.scrollTop + (itemRect.top - sbRect.top) - (sb.clientHeight / 2) + (itemRect.height / 2);
                sb.scrollTo({ top: Math.max(0, targetScroll), behavior: 'smooth' });
              }
              lastCenteredSection = sectionId;
            }
          } else {
            item.element.removeAttribute('aria-current');
          }
        });
        
        // Update mobile part badge based on active section ID
        var badge = document.getElementById('wp35-mobile-part-badge');
        if (badge) {
          if (sectionId === 'part-3-works-cited') {
            badge.textContent = 'References';
          } else if (sectionId === 'sec-v53-appendix') {
            badge.textContent = 'Appendix A';
          } else if (sectionId === 'wp35-cite-drawer') {
            badge.textContent = 'Citation';
          } else if (sectionId.indexOf('part-1') === 0 || sectionId.indexOf('executive-thesis') >= 0) {
            badge.textContent = 'Part I';
          } else if (sectionId.indexOf('part-2') === 0 || sectionId.indexOf('tandahbs-proof-of-trust') >= 0) {
            badge.textContent = 'Part II';
          } else if (sectionId.indexOf('part-3') === 0 || sectionId.indexOf('tanda-proof-of-contribution') >= 0) {
            badge.textContent = 'Part III';
          } else if (sectionId.indexOf('part-4') === 0 || sectionId.indexOf('verifier-workbench') >= 0) {
            badge.textContent = 'Part IV';
          }
        }
      }
    });
  }
  
  /**
   * Set up IntersectionObserver with rootMargin from spec
   */
  function setupIntersectionObserver() {
    if (!window || !('IntersectionObserver' in window)) {
      console.warn('ScrollSpy: IntersectionObserver not supported, falling back to basic scroll tracking');
      return;
    }
    
    const observer = new IntersectionObserver(handleIntersection, {
      rootMargin: INTERSECTION_ROOT_MARGIN,
      threshold: 0
    });
    
    // Observe all sections that have corresponding TOC entries
    sidebarTocLinks.forEach(item => {
      if (item.section) {
        observer.observe(item.section);
      }
    });
  }
  
  /**
   * Passive scroll listener for progress bar width calculation
   */
  function setupScrollProgressListener() {
    // Guard against missing window properties in Node VM mocks
    if (!window || typeof window.innerHeight !== 'number' || typeof window.pageYOffset !== 'number') {
      console.warn('ScrollSpy: Window properties not available for scroll tracking');
      return;
    }
    
    let lastUpdateTime = 0;
    
    const updateProgress = () => {
      const now = Date.now();
      
      // Force first ToC link active when at top of page
      if (window.scrollY <= 8 && sidebarTocLinks.length > 0) {
        sidebarTocLinks.forEach(item => {
          item.element.removeAttribute('aria-current');
        });
        sidebarTocLinks[0].element.setAttribute('aria-current', 'true');
      }
      
      // Deterministically compute active landmark for mobile badge (before throttle)
      const landmarks = [
        ['part-1-executive-thesis', 'Part I'],
        ['part-2-tandahbs-proof-of-trust', 'Part II'],
        ['part-3-tanda-proof-of-contribution', 'Part III'],
        ['part-4-verifier-workbench', 'Part IV'],
        ['sec-v53-appendix', 'Appendix A'],
        ['part-3-works-cited', 'References']
      ];
      
      const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      
      const threshold = window.innerHeight * 0.32;
      let activeLandmark = null;
      
      for (const [id, label] of landmarks) {
        const el = document.getElementById(id);
        if (!el) continue;
        const rect = el.getBoundingClientRect();
        
        // Special checks for References and Appendix A at higher thresholds
        if (id === 'sec-v53-appendix' && rect.top <= window.innerHeight * 0.55) {
          activeLandmark = 'Appendix A';
          break;
        }
        if (id === 'part-3-works-cited' && rect.top <= window.innerHeight * 0.65) {
          activeLandmark = 'References';
          break;
        }
        
        if (rect.top <= threshold && rect.bottom > 0) {
          activeLandmark = label;
          break;
        }
      }
      
      // When within 120px of bottom, force References
      if ((window.innerHeight + scrollTop) >= document.documentElement.scrollHeight - 120) {
        activeLandmark = 'References';
      }
      
      const badge = document.getElementById('wp35-mobile-part-badge');
      if (badge && activeLandmark) {
        badge.textContent = activeLandmark;
      }
      
      // Throttle progress bar updates per spec (120ms)
      if (now - lastUpdateTime < PROGRESS_UPDATE_THROTTLE_MS) {
        return;
      }
      lastUpdateTime = now;
      
      if (!progressFillElement) return;
      
      // Calculate scroll percentage
      const scrollPercent = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
      
      // Update progress fill width
      progressFillElement.style.width = `${Math.min(100, Math.max(0, scrollPercent))}%`;


    };
    
    // Use passive listener for performance
    window.addEventListener('scroll', updateProgress, { passive: true });
    
    // Initial update
    updateProgress();
  }
  
  /**
   * Auto-close mobile TOC drawer when user taps a chapter anchor
   */
  function setupMobileTocAutoClose() {
    if (!mobileTocDetails) return;
    
    const summary = mobileTocDetails.querySelector('summary');
    if (!summary) return;
    
    // Listen for clicks on TOC links within the mobile drawer
    const mobileLinks = mobileTocDetails.querySelectorAll('.wp35-toc-list a[href^="#"]');
    
    mobileLinks.forEach(link => {
      link.addEventListener('click', () => {
        // Close the details element after a brief delay to allow navigation
        setTimeout(() => {
          mobileTocDetails.open = false;
        }, 100);
      });
    });
  }
  
  /**
   * Handle [data-verify-preset] click events (for Formula Card verify chips)
   * Smooth scroll to #part-4-verifier-workbench + trigger tab or lab call
   */
  function setupVerifyPresetHandlers() {
    // Guard against missing DOM APIs in Node VM mocks
    if (!document || !document.querySelectorAll) {
      console.warn('ScrollSpy: Document querySelectorAll not available');
      return;
    }
    
    const verifyChips = document.querySelectorAll('[data-verify-preset]');
    
    verifyChips.forEach(chip => {
      chip.addEventListener('click', (e) => {
        e.preventDefault();
        
        const presetId = chip.getAttribute('data-verify-preset');
        const workbenchSection = document.getElementById('part-4-verifier-workbench');
        
        if (!workbenchSection) {
          console.warn(`ScrollSpy: Verifier workbench section not found`);
          return;
        }
        
        // Smooth scroll to workbench, guard against missing scrollIntoView
        if (typeof workbenchSection.scrollIntoView === 'function') {
          workbenchSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else {
          console.warn('ScrollSpy: scrollIntoView not available');
        }
        
        // Try to click corresponding tab or call lab function
        setTimeout(() => {
          const tabElement = document.querySelector(`#wp27-tab-${presetId}`);
          if (tabElement) {
            tabElement.click();
          } else if (window.__WP2027_LAB && typeof window.__WP2027_LAB[presetId] === 'function') {
            window.__WP2027_LAB[presetId]();
          }
          
          // Update hash without jumping, guard against missing history API
          if (window.history && typeof window.history.pushState === 'function') {
            window.history.pushState(null, null, `#${presetId}`);
          } else {
            console.warn('ScrollSpy: History API not available');
          }
        }, 300);
      });
    });
  }
  

  // =========================================================================
  // Wave DM-10R Rev B: 4 Persona Reader Lens switching
  // =========================================================================
  const LENS_VALID = ['all', 'human', 'builder', 'academic'];

  function getLensFromUrl() {
    if (typeof window === 'undefined' || typeof window.location === 'undefined') return 'all';
    try {
      var params = new URLSearchParams(window.location.search);
      var lens = params.get('lens');
      if (lens && LENS_VALID.indexOf(lens) >= 0) return lens;
    } catch (_e) {}
    return 'all';
  }

  function applyReaderLens(lens) {
    if (!document || !document.querySelector) return;
    var main = document.querySelector('main');
    if (main) main.setAttribute('data-reader-lens', lens);

    // Update aria-pressed on lens buttons
    document.querySelectorAll('[data-set-lens]').forEach(function(btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-set-lens') === lens ? 'true' : 'false');
    });

    // Update status text from I18N if available (resolve per-locale object)
    var statusEl = document.getElementById('wp35-lens-status');
    if (statusEl && typeof I18N !== 'undefined') {
      var curLang = (document.documentElement && document.documentElement.lang) || 'en';
      var lensKey = 'lens_note_' + lens;
      var resolved = I18N[lensKey];
      // If resolved is an object, pick the current locale or fall back to 'en'
      if (resolved && typeof resolved === 'object') {
        resolved = resolved[curLang] || resolved['en'] || '';
      }
      // Assert never contains object-stringification artifacts
      if (resolved && String(resolved).indexOf('[' + 'object Object]') === -1) {
        statusEl.textContent = resolved;
      }
    }

    // Auto-open/close proof folds based on lens
    var proofFolds = document.querySelectorAll('main details:not(.wp35-mobile-toc):not(.wp35-tools-drawer):not(.wp35-cite-drawer)');
    proofFolds.forEach(function(det) {
      if (lens === 'academic') {
        det.open = true;
      } else if (lens === 'human') {
        det.open = false;
      }
    });


    // Hide/show TOC items based on lens (direct <a> children of .wp35-toc-list)
    var tocLists = document.querySelectorAll('.wp35-toc-list');
    tocLists.forEach(function(list) {
      list.querySelectorAll('a').forEach(function(link) {
        var href = link.getAttribute('href');
        if (!href || href.charAt(0) !== '#') return;
        var targetId = href.substring(1);
        var target = document.getElementById(targetId);
        if (!target) return;
        // Check if target section is hidden by current lens
        var computed = window.getComputedStyle(target);
        var isHidden = computed.display === 'none';
        link.style.display = isHidden ? 'none' : '';
      });
    });

    // Sync URL without page reload
    if (typeof window !== 'undefined' && window.history && typeof window.history.replaceState === 'function') {
      try {
        var params = new URLSearchParams(window.location.search);
        params.set('lens', lens);
        window.history.replaceState(null, '', '?' + params.toString() + window.location.hash);
      } catch (_e) {}
    }
  }

  function setupReaderLensSwitcher() {
    if (!document || !document.querySelectorAll) return;
    var lensButtons = document.querySelectorAll('[data-set-lens]');
    lensButtons.forEach(function(btn) {
      btn.addEventListener('click', function() {
        var lens = btn.getAttribute('data-set-lens');
        if (lens && LENS_VALID.indexOf(lens) >= 0) {
          applyReaderLens(lens);
        }
      });
    });
    // Apply initial lens from URL
    applyReaderLens(getLensFromUrl());
  }

  // =========================================================================
  // Wave DM-10R Rev B: Deep Link and Verify Live auto expand
  // =========================================================================
  function openAncestorDetails(el) {
    var node = el;
    while (node && node !== document.body) {
      if (node.tagName === 'DETAILS') {
        node.open = true;
      }
      node = node.parentElement;
    }
  }

  function handleDeepLinkTarget(targetId) {
    if (!document || !targetId) return;
    var target = document.getElementById(targetId);
    if (!target) return;

    // If target is hidden by current lens, reset to "all"
    var main = document.querySelector('main');
    if (main && main.getAttribute('data-reader-lens') !== 'all') {
      applyReaderLens('all');
    }

    if (targetId === 'wp35-cite-drawer') {
      openCiteDrawer();
      return;
    }

    // Open any ancestor <details> elements
    openAncestorDetails(target);

    // Smooth scroll to target
    if (typeof target.scrollIntoView === 'function') {
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    // If target is a theorem section (#T1..#T16), click corresponding tab
    var theoremMatch = targetId.match(/^T(\d+)$/);
    if (theoremMatch) {
      var tNum = theoremMatch[1];
      var tabBtn = document.getElementById('wp27-tab-T' + tNum);
      if (tabBtn && typeof tabBtn.click === 'function') {
        setTimeout(function() { tabBtn.click(); }, 50);
      }
    }
  }

  function setupDeepLinkHandling() {
    if (!document || !window) return;

    // Handle initial hash on load
    if (window.location.hash) {
      var initialId = window.location.hash.substring(1);
      setTimeout(function() { handleDeepLinkTarget(initialId); }, 100);
    }

    // Handle hashchange events
    window.addEventListener('hashchange', function() {
      var id = window.location.hash.substring(1);
      handleDeepLinkTarget(id);
    });

    // Handle [data-verify-preset] clicks for deep-linking
    document.querySelectorAll('[data-verify-preset]').forEach(function(chip) {
      chip.addEventListener('click', function() {
        var presetId = chip.getAttribute('data-verify-preset');
        if (presetId) {
          setTimeout(function() { handleDeepLinkTarget(presetId); }, 50);
        }
      });
    });

    // Handle [data-prefill-challenge] clicks
    document.querySelectorAll('[data-prefill-challenge]').forEach(function(chip) {
      chip.addEventListener('click', function() {
        var challengeId = chip.getAttribute('data-prefill-challenge');
        if (challengeId) {
          setTimeout(function() { handleDeepLinkTarget(challengeId); }, 50);
        }
      });
    });
  }

  // =========================================================================
  // Wave DM-10R Rev B: Utility Strip and Cite Drawer Handlers
  // =========================================================================
  function copyToClipboard(text) {
    if (navigator && navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    // Fallback for older browsers / Node VM mocks
    return Promise.reject(new Error('Clipboard API not available'));
  }


  function openCiteDrawer() {
    var drawer = document.getElementById('wp35-cite-drawer');
    if (!drawer) return;
    drawer.open = true;
    var mobileToc = document.querySelector('details.wp35-mobile-toc');
    if (mobileToc && mobileToc.open) {
      mobileToc.removeAttribute('open');
    }
    history.replaceState(null, '', location.pathname + location.search + '#wp35-cite-drawer');
    var closeBtn = document.querySelector('.wp35-cite-close-x');
    if (closeBtn && typeof closeBtn.focus === 'function') {
      setTimeout(function() { closeBtn.focus(); }, 60);
    }
  }

  function closeCiteDrawer(opts) {
    var drawer = document.getElementById('wp35-cite-drawer');
    if (!drawer) return;
    drawer.open = false;
    drawer.removeAttribute('open');
    if (window.location.hash === '#wp35-cite-drawer' && window.history && window.history.replaceState) {
      window.history.replaceState(null, '', window.location.pathname + window.location.search);
    }
    if (!(opts && opts.noFocus)) {
      var trigger = document.querySelector('a[href="#wp35-cite-drawer"]');
      if (trigger && typeof trigger.focus === 'function') {
        trigger.focus();
      }
    }
  }

  function setupCiteDrawerHandlers() {
    // Intercept clicks on a[href="#wp35-cite-drawer"] in TOC links
    document.querySelectorAll('a[href="#wp35-cite-drawer"]').forEach(function(link) {
      link.addEventListener('click', function(e) {
        e.preventDefault();
        openCiteDrawer();
      });
    });

    // [data-close-cite] clicks
    document.querySelectorAll('[data-close-cite]').forEach(function(btn) {
      btn.addEventListener('click', function(e) {
        e.preventDefault();
        e.stopPropagation();
        closeCiteDrawer();
      });
    });

    // drawer toggle event when closed
    var drawer = document.getElementById('wp35-cite-drawer');
    if (drawer) {
      drawer.addEventListener('toggle', function() {
        if (!drawer.open) {
          closeCiteDrawer({ noFocus: false });
        }
      });
    }

    // Escape key closes drawer
    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape' && drawer && drawer.open) {
        e.preventDefault();
        closeCiteDrawer();
      }
    });

    // Click outside drawer closes it
    document.addEventListener('click', function(e) {
      if (!drawer || !drawer.open) return;
      if (drawer.contains(e.target)) return;
      if (e.target.closest && e.target.closest('a[href="#wp35-cite-drawer"]')) return;
      if (e.target.closest && e.target.closest('[data-toggle-cite]')) return;
      closeCiteDrawer({ noFocus: true });
    });
  }

  function setupUtilityHandlers() {
    if (!document || !document.querySelectorAll) return;

    // [data-copy-verify-cmd]: copy exact curl+sha256sum+python3 command
    document.querySelectorAll('[data-copy-verify-cmd]').forEach(function(btn) {
      btn.addEventListener('click', function() {
        var cmd = 'curl -fsSL -o verify_whitepaper_theorems.py https://tandabill.world/whitepaper/verify_whitepaper_theorems.py && sha256sum verify_whitepaper_theorems.py && python3 verify_whitepaper_theorems.py';
        copyToClipboard(cmd).catch(function() {});
      });
    });

    // [data-trigger-print]: trigger window.print()
    document.querySelectorAll('[data-trigger-print]').forEach(function(btn) {
      btn.addEventListener('click', function() {
        if (typeof window !== 'undefined' && typeof window.print === 'function') {
          window.print();
        }
      });
    });

    // [data-toggle-cite]: toggle cite drawer
    document.querySelectorAll('[data-toggle-cite]').forEach(function(btn) {
      btn.addEventListener('click', function() {
        var drawer = document.getElementById('wp35-cite-drawer');
        if (drawer) {
          if (drawer.tagName === 'DETAILS') {
            drawer.open = !drawer.open;
          } else {
            drawer.classList.toggle('open');
          }
        }
      });
    });

    // [data-copy-bibtex]: copy bibtex code block text with fallback + feedback
    document.querySelectorAll('[data-copy-bibtex]').forEach(function(btn) {
      btn.addEventListener('click', function() {
        var codeEl = document.getElementById('wp35-bibtex-code');
        if (!codeEl || !codeEl.textContent) return;
        var origText = btn.textContent;
        copyToClipboard(codeEl.textContent).catch(function() {
          // textarea fallback
          var ta = document.createElement('textarea');
          ta.value = codeEl.textContent;
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand('copy'); } catch(e) {}
          document.body.removeChild(ta);
        }).finally(function() {
          btn.textContent = 'Copied';
          btn.setAttribute('data-copied', 'true');
          setTimeout(function() {
            btn.textContent = origText;
            btn.removeAttribute('data-copied');
          }, 1600);
        });
      });
    });

    // [data-copy-sha]: copy attribute value with fallback + feedback
    document.querySelectorAll('[data-copy-sha]').forEach(function(btn) {
      btn.addEventListener('click', function() {
        var sha = btn.getAttribute('data-copy-sha');
        if (!sha) return;
        var origText = btn.textContent;
        copyToClipboard(sha).catch(function() {
          var ta = document.createElement('textarea');
          ta.value = sha;
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand('copy'); } catch(e) {}
          document.body.removeChild(ta);
        }).finally(function() {
          btn.textContent = 'Copied';
          btn.setAttribute('data-copied', 'true');
          setTimeout(function() {
            btn.textContent = origText;
            btn.removeAttribute('data-copied');
          }, 1600);
        });
      });
    });
  }

  // =========================================================================
  // Wave DM-10R Rev B: Print Hooks beforeprint afterprint
  // =========================================================================
  function setupPrintHooks() {
    if (typeof window === 'undefined') return;

    var savedStates = [];

    window.addEventListener('beforeprint', function() {
      savedStates = [];
      document.querySelectorAll('main details:not(.wp35-mobile-toc):not(.wp35-tools-drawer):not(.wp35-cite-drawer)').forEach(function(det) {
        savedStates.push({ el: det, wasOpen: det.open });
        det.open = true;
      });
      var citeDrawer = document.getElementById('wp35-cite-drawer');
      if (citeDrawer) {
        if (citeDrawer.tagName === 'DETAILS') {
          savedStates.push({ el: citeDrawer, wasOpen: citeDrawer.open });
          citeDrawer.open = true;
        } else {
          savedStates.push({ el: citeDrawer, wasOpen: citeDrawer.classList.contains('open') });
          citeDrawer.classList.add('open');
        }
      }
    });

    window.addEventListener('afterprint', function() {
      savedStates.forEach(function(item) {
        if (item.el.tagName === 'DETAILS') {
          item.el.open = item.wasOpen;
        } else {
          if (item.wasOpen) {
            item.el.classList.add('open');
          } else {
            item.el.classList.remove('open');
          }
        }
      });
      savedStates = [];
    });
  }

  // Run initialization when DOM is ready, guard against missing document.readyState
  if (document && typeof document.readyState !== 'undefined') {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', () => {
        initialize();
        setupVerifyPresetHandlers();
        setupReaderLensSwitcher();
        setupDeepLinkHandling();
        setupUtilityHandlers();
        setupCiteDrawerHandlers();
        setupPrintHooks();
      });
    } else {
      initialize();
      setupVerifyPresetHandlers();
      setupReaderLensSwitcher();
      setupDeepLinkHandling();
      setupUtilityHandlers();
      setupCiteDrawerHandlers();
      setupPrintHooks();
    }
  } else {
    console.warn('ScrollSpy: Document readyState not available, skipping auto-initialization');
  }
}