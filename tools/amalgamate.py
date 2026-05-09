#!/usr/bin/env python3
import os
import re

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
INCLUDE_DIR = os.path.join(PROJECT_ROOT, "include")
SRC_DIR = os.path.join(PROJECT_ROOT, "src")

class Amalgamator:
    def __init__(self):
        self.included_files = set()

    def expand(self, file_path, is_header=True):
        rel_path = os.path.relpath(file_path, PROJECT_ROOT)
        if rel_path in self.included_files:
            return f"// Skip {rel_path} (already included)\n"
        self.included_files.add(rel_path)

        if not os.path.exists(file_path):
            return f"// Error: {rel_path} not found\n"

        with open(file_path, 'r') as f:
            lines = f.readlines()

        output = []
        output.append(f"// --- Begin of {rel_path} ---\n")
        for line in lines:
            if line.strip() == "#pragma once":
                continue
            
            # Match #include "ftxui/..." or #include <ftxui/...>
            match = re.match(r'#include\s+[<"](ftxui/.*)[>"]', line)
            if match:
                inc_name = match.group(1)
                inc_path = os.path.join(INCLUDE_DIR, inc_name)
                if not os.path.exists(inc_path):
                    inc_path = os.path.join(SRC_DIR, inc_name)
                
                if os.path.exists(inc_path):
                    output.append(self.expand(inc_path, is_header))
                    continue
            
            output.append(line)
        output.append(f"// --- End of {rel_path} ---\n")
        return "".join(output)

    def run(self):
        # 1. Expand public headers into ftxui.hpp
        self.included_files = set()
        public_header_content = self.expand(os.path.join(INCLUDE_DIR, "ftxui/ftxui.hpp"))
        
        cpp_files = [
            "src/ftxui/screen/box.cpp",
            "src/ftxui/screen/color.cpp",
            "src/ftxui/screen/color_info.cpp",
            "src/ftxui/screen/surface.cpp",
            "src/ftxui/screen/screen.cpp",
            "src/ftxui/screen/string.cpp",
            "src/ftxui/screen/terminal.cpp",
            "src/ftxui/dom/automerge.cpp",
            "src/ftxui/dom/selection_style.cpp",
            "src/ftxui/dom/blink.cpp",
            "src/ftxui/dom/bold.cpp",
            "src/ftxui/dom/border.cpp",
            "src/ftxui/dom/box_helper.cpp",
            "src/ftxui/dom/canvas.cpp",
            "src/ftxui/dom/clear_under.cpp",
            "src/ftxui/dom/color.cpp",
            "src/ftxui/dom/composite_decorator.cpp",
            "src/ftxui/dom/dbox.cpp",
            "src/ftxui/dom/dim.cpp",
            "src/ftxui/dom/flex.cpp",
            "src/ftxui/dom/flexbox.cpp",
            "src/ftxui/dom/flexbox_config.cpp",
            "src/ftxui/dom/flexbox_helper.cpp",
            "src/ftxui/dom/focus.cpp",
            "src/ftxui/dom/frame.cpp",
            "src/ftxui/dom/gauge.cpp",
            "src/ftxui/dom/graph.cpp",
            "src/ftxui/dom/gridbox.cpp",
            "src/ftxui/dom/hbox.cpp",
            "src/ftxui/dom/hyperlink.cpp",
            "src/ftxui/dom/inverted.cpp",
            "src/ftxui/dom/italic.cpp",
            "src/ftxui/dom/linear_gradient.cpp",
            "src/ftxui/dom/node.cpp",
            "src/ftxui/dom/node_decorator.cpp",
            "src/ftxui/dom/paragraph.cpp",
            "src/ftxui/dom/reflect.cpp",
            "src/ftxui/dom/scroll_indicator.cpp",
            "src/ftxui/dom/selection.cpp",
            "src/ftxui/dom/separator.cpp",
            "src/ftxui/dom/size.cpp",
            "src/ftxui/dom/spinner.cpp",
            "src/ftxui/dom/strikethrough.cpp",
            "src/ftxui/dom/table.cpp",
            "src/ftxui/dom/text.cpp",
            "src/ftxui/dom/underlined.cpp",
            "src/ftxui/dom/underlined_double.cpp",
            "src/ftxui/dom/util.cpp",
            "src/ftxui/dom/vbox.cpp",
            "src/ftxui/component/animation.cpp",
            "src/ftxui/component/button.cpp",
            "src/ftxui/component/catch_event.cpp",
            "src/ftxui/component/checkbox.cpp",
            "src/ftxui/component/collapsible.cpp",
            "src/ftxui/component/component.cpp",
            "src/ftxui/component/component_options.cpp",
            "src/ftxui/component/container.cpp",
            "src/ftxui/component/dropdown.cpp",
            "src/ftxui/component/event.cpp",
            "src/ftxui/component/hoverable.cpp",
            "src/ftxui/component/input.cpp",
            "src/ftxui/component/maybe.cpp",
            "src/ftxui/component/menu.cpp",
            "src/ftxui/component/modal.cpp",
            "src/ftxui/component/radiobox.cpp",
            "src/ftxui/component/renderer.cpp",
            "src/ftxui/component/resizable_split.cpp",
            "src/ftxui/component/app.cpp",
            "src/ftxui/component/slider.cpp",
            "src/ftxui/component/task.cpp",
            "src/ftxui/component/task_queue.cpp",
            "src/ftxui/component/task_runner.cpp",
            "src/ftxui/component/terminal_input_parser.cpp",
            "src/ftxui/component/util.cpp",
            "src/ftxui/component/window.cpp",
        ]
        
        cpp_content = []
        for cpp_file in cpp_files:
            full_path = os.path.join(PROJECT_ROOT, cpp_file)
            cpp_content.append(self.expand(full_path, is_header=False))
            
        # 3. Write ftxui.hpp
        with open("ftxui.hpp", "w") as f:
            f.write("// FTXUI Amalgamated Header\n")
            f.write("#ifndef FTXUI_AMALGAMATED_HPP\n")
            f.write("#define FTXUI_AMALGAMATED_HPP\n")
            f.write(public_header_content)
            f.write("#endif // FTXUI_AMALGAMATED_HPP\n")
            
        # 4. Write ftxui.cpp
        with open("ftxui.cpp", "w") as f:
            f.write("// FTXUI Amalgamated Implementation\n")
            f.write('#include "ftxui.hpp"\n')
            f.write("\n")
            f.write("".join(cpp_content))

if __name__ == "__main__":
    Amalgamator().run()
