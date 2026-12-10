# Part 19: Terraform Loops, Locals & State Management

## Core Concepts
- **`locals`:** Holds computed expressions or shared tags/prefixes inside a module so values are not repeated across resources.
- **`for_each` vs. `count`:** `count` uses numeric indexes (`[0]`, `[1]`); removing an item from the middle of a list shifts indexes and can recreate downstream resources. `for_each` keys resources by map key or set value, making additions and removals safer.
- **State Locking & Remote State:** Prevents concurrent `terraform apply` runs from corrupting `terraform.tfstate` when multiple engineers or CI/CD pipelines work together.

## Common Interview Questions
1. **When should you prefer `for_each` over `count`?** When managing distinct named resources or maps/sets where item order or middle-element deletion should not shift resource addresses.
2. **What happens if two engineers run `terraform apply` simultaneously without state locking?** Race conditions can overwrite state changes or cause conflicting API calls, leaving state out of sync with real infrastructure.
3. **Why split configuration into reusable modules?** To standardize patterns, reduce copy-paste drift across environments, and isolate inputs and outputs cleanly.
