import os
import importlib
from exceptions import *

foundCipherModules = {}

def ProcessSignature(path : str, dir : str) -> str:
    signature : dict[str, str] = {
        "module" : None,
        "mainEntry" : None,
        "signature" : None,
        "description": None
    }
    with open(os.path.join(dir, path)) as f:
        text = f.read()
        text = text.split(';')
        for split in text:
            if(split.strip() == ''):
                break
            split = split.strip().split(':')
            if(split[0].strip() == "module" and dir != os.getcwd()):
                signature[split[0].strip()] = f"{dir}.{split[1].strip()}"
            else:
                signature[split[0].strip()] = split[1].strip()

        switch = ValidateSignature(signature)
        if(switch == 1):
            return None
        elif(switch == -1):
            return f"Signature {path} in {dir} is invalid: No module or mainEntry specified. Error code: VS-1"
        elif(switch == -2):
            return f"Error with {signature['module']}: Module not found or errors when importing internal modules. Error code: VS-2"
        elif(switch == -3):
            return f"Error in {signature['module']}: No attribute with name {signature['mainEntry']}. Error code: VS-3"
        elif(switch == -4):
            return f"Error in {signature['module']}: Attribute {signature['mainEntry']} is not callable. Error code: VS-4"
    
    return 1

def ValidateSignature(signature : dict[str, str]) -> int:    

    cipherModule = {
        "module" : None,
        "func" : None,
        "name" : None
    }
        
    if(signature["module"] == None or signature["mainEntry"] == None):
        return -1
    
    try:
        module = importlib.import_module(signature["module"])
    except ModuleNotFoundError as e:
        return -2
    
    if(not hasattr(module, signature["mainEntry"])):
        return -3
    
    func = getattr(module, signature["mainEntry"])

    if(not callable(func)):
        return -4
    
    if "name" in signature:
        name = signature["name"]
    else:
        name = module.__name__

    cipherModule["module"] = module
    cipherModule["func"] = func
    cipherModule["name"] = name
    if "description" in signature:
        cipherModule["desc"] = signature["description"]

    foundCipherModules[name] = cipherModule
    return 1

def DetectModules():
    cwd = os.getcwd()
    dirs = [cwd]
    processed = 0
    errors = []
    for dir in dirs:
        for f in os.listdir(dir):
            if(os.path.isdir(f) and f != ".git"):
                dirs.append(f)
                continue
            if os.path.splitext(f)[0] == ".ciphsig" or os.path.splitext(f)[1] == ".ciphsig":
                error = (ProcessSignature(f, dir))
                processed += 1
                if error != None:
                    errors.append(error)
    
    if processed == 0:
        print("No modules found in current folder. Make sure that there is a valid .ciphsig file in one of folders in current folder.")
        return
    
    print(f"Modules processed: {processed}")

    if errors.__len__() > 0:
        print("Following errors occured when processing signatures:\n")
        for error in errors:
            print(error)
    else:
        print("No errors in processed modules")
                
def helpCommand(args : list):
    print()
    if args.__len__() > 1:
        raise IncorrectArgumentsException(f"Too many arguments. Expected argument count: 0 or 1, got {args.__len__()}")
    if args.__len__() == 0:
        for command in commands:
            print(f"{command.upper()}: {commands[command][1]}")
    else:
        if args[0] in commands:
            print(f"{args[0]}: {commands[args[0]][1]}")

def listModules(args : list):
    if args.__len__() > 1:
        raise IncorrectArgumentsException(f"Too many arguments. Expected argument count: 0 or 1, got {args.__len__()}")
    if args.__len__() == 0:
        print("Following modules have been found:")
        for module in foundCipherModules:
            print(f"{module}")
            
def info(args : list):
    programInfo = "A simple plugin based cipher program. Plugins are detected based on .ciphsig files.\n" \
    "Each plugin must have a valid .ciphsig to be loaded. For more info use info ciphsig"
    ciphsigInfo = "Ciphsig files are signature files to detect and recoginse plugins\n" \
    "Valid ciphsig consists of key-value pairs that are separated by \";\" and holds at least following:\n" \
    "module:<name of module>; mainEntry:<name of entry function without (), e.g. main>"

    if(args.__len__() > 1):
        raise IncorrectArgumentsException(f"Too many arguments. Expected argument count: 0 or 1, got {args.__len__()}")
    if(args.__len__() == 0):
        print(programInfo)
    elif(args[0] == "ciphsig"):
        print(ciphsigInfo)
    else:
        if args[0] in foundCipherModules:
            module = foundCipherModules[args[0]]
            print(f"Module name: {module['name']}")
            if "desc" in module:
                print(f"Description: {module['desc']}")
            if "info" in module:
                print(f"Info: {module['info']}")

def exit(args : list):
    pass

commands = {
    "help" : (helpCommand, "Prints help text\nArguments:\n\tcommand - command to get help on, optional\nUsage: help <command>\n"),
    "info" : (info, "Prints out program or module info\nArguments:\n\t module - module to get info on, leave blank for info on program, optional\nUsage: info <module>\n"),
    "list" : (listModules, "Prints out all loaded modules\nArguments:\n\tmodule - check if a module is present, optional\nUsage: list <module>\n"),
    "exit" : (exit, "Exits the program\nArguments: None\nAliases: stop, quit, q\nUsage: exit\n")
}

def main():
    print("Encryption and cipher software")
    exits = ["exit", "stop", "quit", "q"]
    DetectModules()
    running = True
    while running:
        args = input().lower().strip()
        args = args.split(" ")
        command = args[0].strip()
        args.pop(0)
        if command == "":
            continue
        if command in exits:
            running = False
            break
        if command in commands:
            try:
                commands[command][0](args)
            except IncorrectArgumentsException as e:
                print(e)
            continue
        elif command in foundCipherModules:
            foundCipherModules[command]["func"](args)
            continue
        print(f"{command}: Unknown command")


if __name__ == "__main__":
    main()