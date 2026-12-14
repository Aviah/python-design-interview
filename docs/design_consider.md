# Design considerations

Questions worth discussing. Try to answer them for your own design before reading the second part.

**Structure**
* What is the top-level object: a reporter, or a report?
* What are the second-level components: input handlers, calculators, formatters, exporters?
* Which methods does each component expose to the others? What is each component's interface for its clients?
* What is fixed in code, and what is chosen at runtime? Inputs, calculations, formats and languages can probably be mixed and matched at runtime from predefined components.
* Abstract base classes or Protocols? Inheritance or composition?

**Coordination and state**
* How does the report coordinate its components? Does it receive configs and build the components itself, receive ready-made components (strategy via dependency injection), allow swapping them through setters, or use a declarative setup?
* Is the report mutable? Is it built once for a specific report, or can it be updated?
* What state do input and output components hold? One instance per report, or one per target and config, like a service configured once that serves many reports?

**Configuration**
* Each input source and export target works differently and probably needs its own config. How do you keep them separate, easy to extend, and still uniform?

**Validation**
* What needs validating, and where? Some checks belong to configs (e.g. min/max for an input handler); others apply to every input.
* Validating the extracted number sequence is the same for all inputs. Where does that live?

**Errors**
* When something breaks, can you tell where: opening the resource, extracting the numbers, validating, calculating, formatting or exporting?
* How do you keep a consistent interface and consistent top-level exceptions while letting each implementation differ? Hooks? A template method?

**Formatting and export**
* How do the formatter and the exporter share responsibility? Who sets the encoding?
* Several output formats, each exportable to several targets: how do you send one formatted report to more than one target?

**Typing and testing**
* How do you keep static type checking as complete as possible despite the extensibility? Consider `Literal` types for labels and `TypedDict` for configs.
* How do you test it? What makes a test meaningful, rather than just passing?


# Principles behind the answers

These are the general ideas this implementation applies. The specifics are in the code, where short comments mark the deliberate trade-offs. They're one reasonable set of answers, not the only one.

**Composition and dependency injection.** The report is assembled from small, independent components passed in from outside, not built internally from configs. Behavior comes from *which* components you combine, not from flags and branches. New behavior means a new component, not an edit to existing ones.

**Decoupling through small interfaces.** Each component knows only the narrow interface of what it uses: input produces numbers, a calc turns numbers into one value, a formatter turns results into text, an exporter delivers text. No component knows how another one works, so each can be replaced, tested or extended on its own.

**Extensibility.** Extension points are explicit: a new source, stat, language or format is a new unit written against an existing interface. Existing code stays almost untouched, and extensions can't break each other. The cost is upfront structure. A lighter alternative registers plain functions in a dispatch table (see [functional_version.md](functional_version.md)): simpler to read, but every extension edits one central module.

**Boundaries: I/O at the edges, logic in the core.** Reading and writing (files, network, stdout) live only at the edges, in input and export components. Validation, calculations and formatting are pure in-memory logic: deterministic, easy to test, and unaware of where data comes from or goes to. Configuration is resolved at the boundary, when a component is created: required keys are read and defaults applied there, so a missing key fails early. Checking config *values* (e.g. min ≤ max) is left as a practice exercise.

**Well-defined functions.** Each function has one job, explicit inputs and an explicit output. Public methods define the contract; protected hooks hold the varying part. Defaults are resolved once, in one place.

**Domain exceptions.** Each pipeline stage raises its own exception, all under one base exception. Callers can tell *where* something failed and handle the domain errors together, while `raise ... from e` keeps the root cause for debugging. The trade-off: catching the base exception also catches real bugs, wrapped.

**Design patterns, used where they earn their place:**
- **Pipeline:** a fixed sequence of stages, each with one responsibility.
- **Strategy:** interchangeable implementations behind one interface (sources, calcs, formats, targets).
- **Template method:** the base class owns the stable flow and the error handling; subclasses fill in hooks.
- **Dependency injection:** components are created outside and handed in.

**SOLID:**
- **Single responsibility:** fetching, validating, calculating, formatting and delivering are separate.
- **Open/closed:** add a source, stat, language or format by adding code, not by changing existing code. One exception: a new stat also adds its name to the `StatName` type, the price of statically checked labels.
- **Liskov substitution:** any implementation can replace another behind the same interface. Configuration differs per implementation, so it goes through the constructor, not the shared interface.
- **Interface segregation:** each interface is minimal for its clients.
- **Dependency inversion:** the report depends on abstractions, not on concrete sources or formats.

**Explicit decisions about change.** What is fixed and what can be swapped, and what is immutable, are design decisions; each one should be deliberate, visible and enforced. A type parameter can fix a component; immutability can be enforced by the code, not just by convention.

**Types as part of the design.** `Literal` labels, typed configs and generics let a static type checker verify much of the wiring, even in an extensible design. The types document the contracts.

**Tests that reflect the design.** Clear boundaries make each component testable in isolation, with only its neighbors replaced. Good tests check behavior against independently known answers, not internals or values recomputed by the same code. End-to-end tests confirm the parts fit together, and that failures happen at the right stage without side effects.