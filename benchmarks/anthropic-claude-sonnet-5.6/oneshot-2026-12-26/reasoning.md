I'm putting together a single self-contained HTML page, so I'll keep it free of invented claims: the SMF Wisdom Forge offer is free books, and I won't describe any apps as free or name a price.

I'm settling on three groups for the page instead of seven, pairing Snaptray and LifeXP under play and growth, Glassline and RoamWrapped under exploring, and StoryBox, ShelfChef, and Wisdom Forge under home and family. For the Android side, I'll just note that Google Play apps are coming soon, with no links and no claims about which apps will arrive there.

Next I'm sketching the visual concept: a dark night-sky background with an aurora gradient, and a hero area with app tiles orbiting and linking down to their cards. Each app gets its own animated illustration, like a snapping tray for SnapTray, a rotating globe for Glassline, and a boss health bar for LifeXP, with a note that these are artwork rather than screenshots.

I'm settling on the page's look: an editorial dark theme with warm serif headings, alternating art and text cards, and a sticky nav with category links. I'm also planning light touches like a reveal on scroll, reduced-motion support, and a mouse spotlight on the cards, with content still visible if JavaScript is off.

Now I'm wrapping up the details for each app card: the privacy policy and support links for SnapTray, the Glassline description, and the iOS 17 requirement, with Wisdom Forge left without a listed requirement. I'm using a plain "View on the App Store" button instead of the Apple badge, and I'm stating the count as six live on the App Store with one in review. Next I'm starting the code, with per-app accent colors as CSS variables and inline SVG artwork.

I'm laying out the hero as a human-AI lab headline on the left, with seven app icons orbiting a central SMF mark on the right, spaced evenly around a circle and floating gently with CSS.

Next I'm working out the orbit of seven app icons around the center mark, placing each one at an even angle on the circle. I'm also planning the icon artwork as reusable gradient-backed symbols, using a hidden SVG so the gradients still render. Then I'll add a reveal-on-scroll effect with an IntersectionObserver, and a separate Google Play panel marked as coming soon with no link.

I'm adding a platform tag to each card and a compact index of the apps in three columns ahead of the detailed cards.

