+++
id = "CODE-4"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["code"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Errors are never swallowed"
short = "Errors are handled or passed on with context, never swallowed; a failure is never reported as success."
+++

## Rule

Handle an error or pass it on with context; never swallow it. Write no empty `catch` and ignore
no error result that carries meaning. Never report a failed action as a success, whether in the
interface, in a log, in an exit code or in a hand-over.

## Why

A swallowed error surfaces later at a place that has nothing to do with its cause. A false
success message costs exactly the trust it is there for, and people go on working with a result
that does not exist.

## Example

```go
data, err := os.ReadFile(path)
if err != nil {
    return fmt.Errorf("read config %s: %w", path, err)
}
```

A backup job whose upload fails exits with a non-zero code and names the file that failed,
instead of logging "done".
