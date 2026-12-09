"""Run the OpenHands agent. Subscription authentication is the default."""

import argparse
import os
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("OPENHANDS_SUPPRESS_BANNER", "1")
os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
from openhands.sdk import (
    LLM,
    Action,
    Agent,
    Conversation,
    Observation,
    Tool,
    ToolDefinition,
    register_tool,
)
from openhands.sdk.llm.auth.openai import OPENAI_CODEX_MODELS
from openhands.sdk.tool import ToolExecutor
from pydantic import Field, SecretStr

from desk import IMAGE, ITERATIONS, episode, save_json
from submission import CASES


class ShellAction(Action):
    command: str = Field(
        description="Bash command in /work. Use a heredoc for Python or writing files.",
        min_length=1,
        max_length=60000,
    )


class ShellObservation(Observation):
    pass


class ShellExecutor(ToolExecutor[ShellAction, ShellObservation]):
    def __init__(self, env):
        self.env = env

    def __call__(self, action, conversation=None):
        return ShellObservation.from_text(self.env.shell(action.command))


class WorkspaceShellTool(ToolDefinition[ShellAction, ShellObservation]):
    @classmethod
    def create(cls, conv_state=None, **kwargs):
        return [
            cls(
                description="Execute Bash inside the offline case container. Read /records. Persist scripts and answers in /work. Each call starts in /work. 40 seconds and 24KB per command.",
                action_type=ShellAction,
                observation_type=ShellObservation,
                executor=ShellExecutor(ENVIRONMENTS[kwargs["session"]]),
            )
        ]


ENVIRONMENTS = {}
register_tool("WorkspaceShellTool", WorkspaceShellTool)


def driver_for(llm):
    @contextmanager
    def session(env, log):
        with tempfile.TemporaryDirectory(prefix="empty-oh-") as empty:
            sid = Path(empty).name
            ENVIRONMENTS[sid] = env
            try:
                agent = Agent(
                    llm=llm,
                    tools=[Tool(name="WorkspaceShellTool", params={"session": sid})],
                )
                limits = []

                def on_event(event):
                    if getattr(event, "code", None) == "MaxIterationsReached":
                        limits.append("MaxIterationsReached")
                    if type(event).__name__ == "ActionEvent":
                        action = getattr(event, "action", None)
                        if hasattr(action, "message"):
                            log(dict(finish_message=action.message))

                conv = Conversation(
                    agent=agent,
                    workspace=empty,
                    visualizer=None,
                    callbacks=[on_event],
                    max_iteration_per_run=ITERATIONS,
                )

                def play(prompt):
                    conv.send_message(prompt)
                    try:
                        conv.run()
                    except Exception:
                        if limits:
                            return False
                        raise
                    if limits:
                        return False
                    status = conv.state.execution_status.value
                    log(dict(openhands_status=status))
                    if status == "error":
                        raise RuntimeError("OpenHands reported an execution error")
                    return status == "finished"

                try:
                    yield play
                finally:
                    conv.close()
            finally:
                ENVIRONMENTS.pop(sid, None)

    return session


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=[*CASES, "all", "models", "login"])
    parser.add_argument("--model", default="gpt-6.2-sol")
    parser.add_argument(
        "--auth", choices=["browser", "device_code", "api"], default="browser"
    )
    parser.add_argument("--runs", type=Path, default=Path("runs"))
    args = parser.parse_args()
    if args.case == "models":
        print("SDK subscription allowlist only. Your account access may differ.")
        print(*sorted(OPENAI_CODEX_MODELS), sep="\n")
        return
    if args.case != "login":
        if not shutil.which("docker"):
            parser.error("Docker Engine or Docker Desktop required. See README.md.")
        subprocess.run(
            ["docker", "image", "inspect", IMAGE], check=True, stdout=subprocess.DEVNULL
        )
    if args.auth == "api":
        if args.case == "login" or not args.model.startswith("openai/"):
            parser.error(
                "For billed API trials specify --auth api --model openai/MODEL and a case."
            )
        llm = LLM(model=args.model, api_key=SecretStr(os.environ["OPENAI_API_KEY"]))
    else:
        if args.model not in OPENAI_CODEX_MODELS:
            parser.error("Unsupported by installed SDK. Run python run.py models.")
        llm = LLM.subscription_login(
            vendor="openai", model=args.model, auth_method=args.auth
        )
        if not llm.is_subscription:
            raise RuntimeError("Subscription mode unavailable. Refusing fallback.")
        if args.case == "login":
            print("Subscription login succeeded. No inference requested.")
            return
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    root = args.runs / stamp
    root.mkdir(parents=True)
    save_json(
        root / "settings.json",
        dict(model=args.model, auth=args.auth, agent="OpenHands", case=args.case),
    )
    progress = {}
    for k in CASES if args.case == "all" else [args.case]:
        print(f"{k} starting in {root}", flush=True)
        try:
            s = episode(k, root / k, driver_for(llm))
        except Exception as exc:
            save_json(root / "interrupted.json", dict(case=k, error=type(exc).__name__))
            raise
        progress[k] = {
            field: s[field] for field in ("completed", "attempts", "committed")
        }
        save_json(root / "summary.json", progress)
        print(k, progress[k], flush=True)


if __name__ == "__main__":
    main()
