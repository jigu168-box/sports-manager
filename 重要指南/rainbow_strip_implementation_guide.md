# Technical Guide: Premium Rainbow Strip (Neon Border) Effect

This document details the technical implementation of the "Premium Rainbow Strip" effect used in the Physical Test and National Standards dashboards. This effect features a dynamic, hollowed-out neon edge with a "breathing" growth animation.

## 1. Core Visual Objectives
- **Hollow Core**: Zero color filling inside the card to ensure content readability.
- **Dynamic Growth**: The border "grows" downwards on hover and "shrinks" back on leave.
- **Natural Fade**: Smooth vertical dissipation at the ends (feathering).
- **Z-Index Safety**: Guaranteed to sit behind the card content but in front of the card background.

## 2. Technical Stack
- **CSS3 Masking**: `mask-image`, `mask-composite`, `mask-size`.
- **CSS Variables**: Used for theme-specific gradients (`--theme-gradient`).
- **Pseudo-elements**: Implementation via `::before`.

## 3. The "Definitive" CSS Logic

### A. The Double-Mask Strategy
To create a hollow border that also has a vertical fade, we combine two layers of masks using `mask-composite`.

```css
.kpi-card::before {
  /* 1. Mask Layering Logic */
  -webkit-mask-image: 
    linear-gradient(to bottom, #fff 0%, transparent 100%), /* Layer A: Control Vertical Fade/Growth */
    linear-gradient(#fff, #fff);                          /* Layer B: Solid Block for Hollowing */
  
  -webkit-mask-clip: border-box, content-box;
  
  /* The "xor" / "subtract" magic: 
     Removes the content-box shape from the border-box shape, 
     but only within the dimensions allowed by Layer A. */
  -webkit-mask-composite: source-out; 
  mask-composite: subtract;
  
  /* 2. Dynamic Size Control */
  -webkit-mask-size: 100% 24px, 100% 100%; /* Default: Short (24px) */
  mask-size: 100% 24px, 100% 100%;
}
```

### B. Dynamic Growth Animation
We animate `mask-size` instead of `height` or `clip-path` for a much smoother, hardware-accelerated transition.

```css
.kpi-card::before {
  transition: all 0.6s cubic-bezier(0.16, 1, 0.3, 1); /* Premium elastic curve */
}

.kpi-card:hover::before {
  -webkit-mask-size: 100% 55px, 100% 100%; /* Growth: Extends to 55px */
  mask-size: 100% 55px, 100% 100%;
  padding: 3.5px; /* Subtle thickness increase */
}
```

### C. Theme Mapping
Use CSS variables to keep the logic DRY (Don't Repeat Yourself).

```css
.kpi-total { --theme-gradient: linear-gradient(135deg, #8B5CF6, #6366F1); }
.kpi-green { --theme-gradient: linear-gradient(135deg, #10B981, #34D399); }
```

## 4. Implementation Steps for New Components

1.  **Add CSS Classes**: Ensure the target parent (Card) has `position: relative`, `overflow: hidden`, and a specific theme class.
2.  **Stat Content Layering**: Wrap card content in a container with `position: relative` and `z-index: 2` to ensure it stays above the border.
3.  **Apply Pseudo-element**: Copy the `.kpi-card::before` CSS block.
4.  **Define Variable**: set `--theme-gradient` in your theme class.

## 5. Key Design Choices
- **Why not `border-image`?** `border-image` doesn't support `border-radius` well in many browsers.
- **Why not `clip-path`?** `clip-path` creates "hard" edges. Using a gradient mask allows for the "feathered" fade-out look.
- **Why `destination-out` / `subtract`?** This is the most robust way to ensure the center is *truly* empty, allowing any background pattern or content to show through without color leakage.
