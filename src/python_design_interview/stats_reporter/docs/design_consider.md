


# Design considerations

A few discussion points.

* Top level object: Reporter?

* 2nd level: Input handler, exporter, calculator, formatter?

* What validations do we need? where does it go? Validation is related to configs (e.g. min/max provided to the input handler)? Global, always run validation?

* The validation of the extracted number sequence is the same for all inputs

* Probably each input source and export target works differently, and requires separate different config

* Separate and easily extend input sources and export targets, with different configs

* Multiple output formats, each can be exported to multiple export targets

* How the "Report" entity coordinates the next level components like formatters, calculators, exporters? should it get the configs and instantiate? accept them on init (strategy via dep. injection)? add set methods that allows to dynamically change them? with declarative syntax?

* The report entity is mutable? created once as a factory for specific report? updatable?

* Isolate errors when things break, pinpoint exception when opening a resource, extract the sequence, validate it, etc

* Keep consistent interface and top level exceptions, yet allow to override the implementation. Hooks? template?

* What methods are known and used by other components? clear interface for client for each component

* What is structurally defined by code, what is set on run time? composition? Probably the mix and match of input, format, selected calculations and lang may be flexibly selected at runtime, using predefined components. 

* What is the state of the input/output instances? one per report? per target and config, like a service that is configured on initialization and serve multiple reports?

* How responsibility is shared between "formatter" and "exporter"? e.g. who sets encoding? How can formatted output dispatched to multiple export targets?

* Allow static type checkers to cover as much as possible despite the extensibility, consider literals typing for the labels, and type dict for the configs