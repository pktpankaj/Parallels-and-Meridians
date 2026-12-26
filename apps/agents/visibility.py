"""What one person may see of a step. Pages and APIs both use this, so they cannot disagree."""


def visible_step(step, access):
    """The step's data for this viewer. Withheld when they could not read it at the source."""
    action = step.action
    if action is None or access.decide(action.view_permission, action.feature) != "included":
        return {"preview": [], "result": {}, "error": "", "withheld": True}
    result = action.project(access, step.result) if action.project else step.result
    return {"preview": step.preview, "result": result, "error": step.error, "withheld": False}


def visible_error(run, access):
    """A run repeats the error of the step that stopped it, so the same rule applies."""
    failed = [step for step in run.steps.all() if step.status == step.Status.FAILED]
    return "" if any(visible_step(step, access)["withheld"] for step in failed) else run.error
