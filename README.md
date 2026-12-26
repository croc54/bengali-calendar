# Bengali Calendar

A Python implementation of the Bengali calendar with Gregorian-to-Bengali
and Bengali-to-Gregorian date conversion, Bengali month-start calculations,
and selectable astronomical calculation methods.

The project aims to provide a flexible implementation of Bengali calendar
rules. Different regional calendars and almanacs may use different
astronomical conventions and calculation parameters. The results of this
project should therefore not be assumed to match every published Bengali
calendar.

## Features

- Gregorian to Bengali date conversion
- Bengali to Gregorian date conversion
- Bengali month-start calculations for a Gregorian year
- Selectable calculation methods
- Command-line interface

## Calculation methods

### Drik

The default method uses astronomical calculations based on modern ephemeris
data together with the project's Bengali civil-calendar rules.

### Surya Siddhanta

An experimental implementation inspired by traditional Surya Siddhanta
astronomical methods.

This method is still under development and should be treated as an
experimental calculation model. Its results may differ from other
implementations of Surya Siddhanta and from regional Bengali almanacs.

Use `--method` to select a calculation method.

## Requirements

- Python 3.14 or later
- pyswisseph
- SciPy

## Installation

### Install directly from GitHub

```bash
pip install git+https://github.com/croc54/bengali-calendar.git
```

### Install from source

```bash
git clone https://github.com/croc54/bengali-calendar.git
cd bengali-calendar
pip install .
```

## Command-line usage

The command is available as `bengali-calendar`, with the shorter alias
`bcal`.

### Help

```bash
bengali-calendar --help
bcal --help
```

### Convert Gregorian to Bengali

```bash
bcal to-bengali 2026-10-14
```

Select a calculation method:

```bash
bcal --method drik to-bengali 2026-10-14
bcal --method suryasiddhanta to-bengali 2026-10-14
```

### Convert Bengali to Gregorian

```bash
bcal to-gregorian 27 Ashwin 1433
```

### List Bengali month starts

```bash
bcal month-start 2027
```

Select a calculation method:

```bash
bcal --method drik month-start 2027
bcal --method suryasiddhanta month-start 2027
```

The default method is `drik`.

## License

This project is licensed under the MIT License.
See [LICENSE](LICENSE) for details.
