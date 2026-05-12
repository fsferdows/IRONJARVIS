on run argv
    set argList to argv as list
    try
        log_msg("--- Execution Started ---")
        set argCount to count of argList
        if argCount > 0 then
            set cmdType to item 1 of argList
            log_msg("Command: " & cmdType)
            
            if cmdType is "click" then
                set x to item 2 of argList
                set y to item 3 of argList
                do_click(x, y)
            else if cmdType is "type" then
                set txt to item 2 of argList
                do_type(txt)
            else if cmdType is "press" then
                set k to item 2 of argList
                do_press(k)
            else
                log_msg("Unknown command type: " & cmdType)
            end if
        else
            log_msg("No arguments provided.")
        end if
        log_msg("Status: SUCCESS")
    on error errMsg number errNum
        log_msg("ERROR (" & errNum & "): " & errMsg)
    end try
end run

on log_msg(txt)
    try
        set logPath to POSIX path of ((path to library folder from user domain as text) & "Logs:JARVIS_Bridge.log")
        set stamp to (current date) as text
        set logEntry to stamp & " | " & txt & return
        set fp to open for access logPath with write permission
        write logEntry to fp starting at eof
        close access fp
    on error
        try
            close access logPath
        end try
    end try
end log_msg

on do_click(x, y)
    log_msg("Clicking at " & x & ", " & y)
    tell application "System Events"
        click at {x, y}
    end tell
end do_click

on do_type(txt)
    log_msg("Typing: " & txt)
    tell application "System Events"
        keystroke txt
    end tell
end do_type

on do_press(k)
    log_msg("Pressing: " & k)
    tell application "System Events"
        if k is "enter" then
            key code 36
        else if k is "tab" then
            key code 48
        else if k is "space" then
            key code 49
        else if k is "down" then
            key code 125
        else if k is "up" then
            key code 126
        end if
    end tell
end do_press
