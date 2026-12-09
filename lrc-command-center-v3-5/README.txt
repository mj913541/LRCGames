Open index.html in Chrome. Keep styles.css, app.js and assets together. Upload the entire folder to LRCQuest.org. Existing local settings are retained on the same origin. Illustrations are cropped from the approved Link sheet. Animations are gentle CSS motion, not frame-by-frame animation. Google Slides and media URLs still require configuration.

V2.1: new seating and quiet meeting illustrations, numbered larger routine cards, no duplicate student status badges.

V2.2: six cards in four-plus-two layout, new material and book illustrations, short labels.

V2.8: Teacher gear PIN is 9134. Change TEACHER_PIN in app.js before publishing if desired. This is a client-side convenience lock, not secure authentication. Set today's rotation and return to live schedule before leaving the screen for a substitute. Reloading starts in locked substitute mode. Fullscreen remains available.

V2.9: On every page load, choose A–E and teacher or substitute. Teacher requires PIN 9134; substitute does not. Both start in student view; gear requires PIN. This is a local convenience lock, not secure authentication.

V3.0: rotation-calendar.js contains official dated A–E assignments. Replace this file annually. Unlisted dates (including emergency makeup days) require manual selection. Startup and gear PIN fields are masked by the browser. Calendar confirmation is required.

V3.3: Successful teacher startup PIN unlocks the gear for the current page session. Reloading or returning to substitute mode clears the authorization. Substitute gear access requires PIN.

V3.4: Horizontal routine cards above the countdown; side-by-side media below. Portrait screens stack media. Existing planner and startup logic retained.

V3.5: Fix countdown segment stacking caused by inherited column flex layout; render segments directly in the timeline on initial render and timer updates.
