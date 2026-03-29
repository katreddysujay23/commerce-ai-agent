# Catalog Contract

This document defines the locked catalog conventions for the commerce AI agent project.

## Purpose

The catalog is the single source of truth for:

- product retrieval
- product recommendation
- product API responses
- image-to-product mapping
- future embedding generation

These conventions are frozen before Phase 3 so that backend services and APIs can rely on a stable contract.

---

## File Location

Catalog file:

`backend/data/catalog.json`

Product image directory:

`backend/data/product_images/`

---

## Supported Categories

These category values are allowed and must not change:

- `sports_tshirts`
- `casual_tshirts`
- `running_shoes`
- `backpacks`
- `headphones`
- `smart_watches`
- `water_bottles`

---

## Required Product Fields

Every product object in `catalog.json` must contain:

- `id`
- `title`
- `brand`
- `category`
- `price`
- `currency`
- `description`
- `attributes`
- `use_case_tags`
- `color`
- `rating`
- `review_count`
- `inventory_status`
- `image_path`

---

## Field Conventions

### id
- must be unique
- must be lowercase snake_case
- must follow category-based numbering

Examples:
- `backpacks_001`
- `running_shoes_012`
- `smart_watches_006`

### title
- user-facing product title
- should be clean and readable

### brand
- short normalized brand name
- example: `AeroFit`

### category
- must be one of the supported categories only

### price
- numeric
- must be greater than 0

### currency
- always `USD`

### description
- must be non-empty
- should explain the product clearly in 1–2 sentences

### attributes
- must be a non-empty list
- values should be lowercase snake_case strings

Examples:
- `lightweight`
- `noise_cancelling`
- `water_resistant`

### use_case_tags
- must be a non-empty list
- values should be lowercase snake_case strings

Examples:
- `gym`
- `daily_use`
- `office_commute`

### color
- lowercase normalized string
- example: `black`, `white`, `blue`

### rating
- numeric
- allowed range: `0.0` to `5.0`

### review_count
- integer
- must be `0` or greater

### inventory_status
Allowed values:
- `in_stock`
- `low_stock`
- `out_of_stock`

### image_path
- relative path from `backend/data/`
- must point to one local primary image

Example:
- `product_images/backpacks_001.jpg`

---

## Image Naming Rules

Each product must have exactly one primary image.

The image filename must match the product ID exactly.

Examples:
- product id: `headphones_004`
- image file: `headphones_004.jpg`

- product id: `sports_tshirts_010`
- image file: `sports_tshirts_010.jpg`

All product images should use the `.jpg` extension.

---

## Validation Rules

The catalog validator must enforce:

- file exists
- valid JSON
- top-level list
- required fields present
- unique IDs
- valid categories
- valid numeric fields
- non-empty attributes
- non-empty use_case_tags
- valid inventory_status
- image file exists

---

## Freeze Rule

After this contract is locked:

- do not rename fields
- do not rename categories
- do not change image path conventions
- do not change ID format
- do not introduce inconsistent naming

Any future change must be deliberate and updated in both:
- this contract
- the validator