#!/usr/bin/env python3

import datetime
import html
import operator
import sys
from pathlib import Path
from types import SimpleNamespace

config = SimpleNamespace(
    {
        "postfixes": SimpleNamespace(
            {
                "hide": [
                    ".css",
                    ".js",
                ],
                "raw": [
                    ".html",
                    ".pdf",
                ],
                "image": [
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".gif",
                ],
                "ignore": [],
                "link": [".link"],
            }
        ),
        "ignore": [
            ".DS_Store",
            ".git",
            ".fleet",
            ".idea",
            ".vscode",
        ],
        "username": "awaje",
        "groupname": "awaje",
        "hostname": "awaje",
        "guestname": "guest",
    }
)


def format_path(path: str) -> str:
    if path[-1] == "/":
        return path
    else:
        return path + "/"


def get_parent(path: str) -> str:
    return path.rsplit("/", 2)[0] + "/"


def main():
    if len(sys.argv) < (3 + 1):
        print("please provide directory, base path, and output file")
        sys.exit(1)

    base_output = Path(sys.argv[2])
    if not base_output.is_dir():
        base_output.mkdir()
    go_through_dir(Path(sys.argv[1]), base_output, format_path(sys.argv[3]))


def go_through_dir(
    dir_: Path, base_output: Path, base_path: str, is_first: bool = True
):
    if is_first:
        print("DIR:      " + base_path)

        with open(base_output / "index.html", "w") as output:
            output.write(dir_listing(dir_, base_path))

    for file in dir_.iterdir():
        if file.is_file():
            if file.name in config.ignore or file.name.endswith(
                tuple(config.postfixes.ignore)
            ):
                print("IGNORING: " + base_path + file.name)
            elif (
                file.name.endswith(tuple(config.postfixes.hide))
                or file.name.endswith(tuple(config.postfixes.raw))
                or file.name.endswith(tuple(config.postfixes.image))
            ):
                with open(base_output / file.name, "wb") as output:
                    output.write(get_raw(file))
                print("RAW:      " + base_path + file.name)
            elif file.name.endswith(tuple(config.postfixes.link)):
                print("LINK:     " + base_path + file.name.rsplit(".", 2)[0])
                print("ERROR:    ***** NOT IMPLIMENTED *****")
            else:
                with open(base_output / (str(file.name) + ".html"), "w") as output:
                    output.write(cat_listing(file, base_path))
                print("FILE:     " + base_path + file.name)

        elif file.is_dir():
            print("DIR:      " + base_path + file.name + "/")
            if not (base_output / file.name).is_dir():
                (base_output / file.name).mkdir()

            with open(base_output / file.name / "index.html", "w") as output:
                output.write(dir_listing(file, base_path + file.name + "/"))

            go_through_dir(
                file, base_output / file.name, base_path + file.name + "/", False
            )


def cat_listing(path: Path, base_path: str):
    return put_in_body(
        [ls_cmd(path.parent, base_path), cat_cmd(path, base_path), prompt(base_path)],
        base_path,
    )


def dir_listing(path: Path, base_path: str):
    return put_in_body([ls_cmd(Path(path), base_path), prompt(base_path)], base_path)


def put_in_body(elements: list[str], base_path: str):
    base_path = base_path.strip()
    return f"""<html lang="en">
        <head>
            <title>{config.guestname}@{config.hostname}:~{"" if base_path == "/" else base_path}$</title>
            <link rel="stylesheet" type="text/css" href="/style.css">
        </head>
        <body>
            {"".join(elements)}
        </body>
    </html>"""


def ls_cmd(path: Path, base_path: str) -> str:
    files = []
    lengths = [0, 0, 0, 0, 0, 0, 0, 0, 0]

    for file in path.iterdir():
        if file.is_file() and (
            file.name not in config.ignore
            and not file.name.endswith(tuple(config.postfixes.ignore))
            and not file.name.endswith(tuple(config.postfixes.hide))
        ):
            files.append(
                [
                    "-rw-r--r--",
                    "1",
                    config.username,
                    config.groupname,
                    str(file.stat().st_size),
                    datetime.datetime.fromtimestamp(file.stat().st_mtime).strftime(
                        "%b"
                    ),
                    str(datetime.datetime.fromtimestamp(file.stat().st_mtime).day),
                    str(datetime.datetime.fromtimestamp(file.stat().st_mtime).year),
                    file.name,
                ]
            )
        if file.is_dir() and (
            file.name not in config.ignore
            and not file.name.endswith(tuple(config.postfixes.ignore))
        ):
            files.append(
                [
                    "drwxr-xr-x",
                    str(sum(1 for _ in file.iterdir()) + 2),
                    config.username,
                    config.groupname,
                    "4096",
                    datetime.datetime.fromtimestamp(file.stat().st_mtime).strftime(
                        "%b"
                    ),
                    str(datetime.datetime.fromtimestamp(file.stat().st_mtime).day),
                    str(datetime.datetime.fromtimestamp(file.stat().st_mtime).year),
                    file.name,
                ]
            )

    files.append(
        [
            "drwxr-xr-x",
            str(sum(1 for _ in path.iterdir()) + 2),
            config.username,
            config.groupname,
            "4096",
            datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime("%b"),
            str(datetime.datetime.fromtimestamp(path.stat().st_mtime).day),
            str(datetime.datetime.fromtimestamp(path.stat().st_mtime).year),
            ".",
        ]
    )

    files.append(
        [
            "drwxr-xr-x",
            str(sum(1 for _ in path.parent.iterdir()) + 2),
            config.username,
            config.groupname,
            "4096",
            datetime.datetime.fromtimestamp(path.parent.stat().st_mtime).strftime("%b"),
            str(datetime.datetime.fromtimestamp(path.parent.stat().st_mtime).day),
            str(datetime.datetime.fromtimestamp(path.parent.stat().st_mtime).year),
            "..",
        ]
    )

    files = sorted(files, key=operator.itemgetter(-1))

    for row in range(len(files)):
        for col in range(len(files[row])):
            lengths[col] = max(lengths[col], len(files[row][col]))

    output = prompt(base_path, "ls -al")

    for row in files:
        output += "<span>"
        for col in range(len(row) - 1):
            output += (
                "&nbsp;" * (lengths[col] - len(row[col])) + html.escape(row[col]) + " "
            )
        if row[0][0] == "d":
            if row[-1] == ".":
                output += f'<a href="{base_path}" class="dir">.</a></span><br>\n'
            elif row[-1] == "..":
                output += (
                    f'<a href="{get_parent(base_path)}" class="dir">..</a></span><br>\n'
                )
            else:
                output += f'<a href="{base_path}{row[-1]}/" class="dir">{html.escape(row[-1])}</a></span><br>\n'
        elif row[0][0] == "-":
            output += f'<a href="{base_path}{row[-1]}.html" class="file">{html.escape(row[-1])}</a></span><br>\n'
        else:
            output += f"{html.escape(row[-1])}</span><br>\n"

    return output


def cat_cmd(path: Path, base_path: str):
    with open(path, "r") as file:
        contents = file.read()
    return f"{prompt(base_path, f'cat {path.name}')}<pre>{html.escape(contents)}</pre>"


def get_raw(path: Path, _base_path: str = ""):
    with open(path, "rb") as file:
        contents = file.read()
    return contents


def prompt(path: str, command: str = ""):
    path = path.strip()
    return f'<span><span class="user">{config.guestname}@{config.hostname}</span>:<span class="path">~{"" if path == "/" else path}</span>${"" if command.strip == "" else " " + command}</span><br>\n'


if __name__ == "__main__":
    main()
