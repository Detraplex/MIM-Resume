#Configuartion from
#    app.ini
#    credentials.ini
#    command line (unless run with proxied=True)
#in that order


import argparse
import configparser
import logging
import os

logging.basicConfig(format="%(levelname)s:%(message)s", level=logging.INFO)

log = logging.getLogger(__name__)
HERE = os.path.dirname(__file__)

def command_line_args():
    """
    returns namesapace with settings from command line
    """
    log.debug("-> Command line args")
    parser = argparse.ArgumentParser(description="SimplePythonPageServer Auto Checker")
    parser.add_argument(
        "-D",
        "--debug",
        dest="DEBUG",
        action="store_const",
        const=True,
        help="Turn on debugging and verbose logging"
    )
    parser.add_argument(
        "-P",
        "--port",
        type=int,
        dest="PORT",
        help="Port for built in flask server (this will only work for the built in flask server)"
    )
    parser.add_argument(
        "-C",
        "--config",
        type=str,
        help="Alternate configuration file"
    )
    parser.add_argument(
        "--project",
        type=str,
        help="Use configuration section"
    )

    cli_args = parser.parse_args()

    log.debug("<- Command line args: {}".format(cli_args))
    return cli_args

def fake_cli_args():
    """
    when running a proxy like gunicorn, the commands are run from the proxy not the machine, so it is ignored.
    we will create an empty cli_args instead so the structure is compatible within the namespace
    """
    log.debug("-> Fake cli args")
    parser = argparse.ArgumentParser(description="SimplePythonPageServer: Web Server")
    cli_args = parser.parse_args([])
    log.debug("<- Command Line Args: {}".format(cli_args))
    return cli_args

def config_file_args(config_file_paths, Project=None):
    """
    Return a dict of values from the config file(s) accessins them in the otder that they appear in the config_file_paths
    If kwerg(s) is provided then, take the values from that section if the file exists, otherwise use DEFAULTS
    """
    log.debug("-> Config file args")
    config = configparser.ConfigParser()
    for path in config_file_paths:
        relative = os.path.join(HERE, path)
        if os.path.exists(path):
            log.info("Configuration from {}".format(path))
            config.read(path)
        elif os.path.exists(relative):
            log.info("Configuration from {}".format(path))
            config.read(path)
        else:
            log.info("No Configuration file {}; skipping".format(path))
    
    section = Project or "Default"
    log.debug("Using Configuration from {}".format(section))
    args = config[section]
    log.debug("<- config file args {}".format(section))
    return args

def imply_types(ns: dict):
    """
    convert values to implied types.
    assume the strings of digests are ints and True/False will be bools
    """
    for var in ns:
        val = ns[var]
        if type(val) != str:
            continue
        if val.lower() == "true":
            ns[var] = True
        if val.lower() == "false":
            ns[var] = False
        if val.isdecimal():
            ns[var] = int(val)

def configuration(proxid=False):
    """
    Returns namespace (object) of config vals, deffering to cmd line args over config file vals
    when proxid is true the cmd line is no read and the configuration must come from the config.ini file (proxies may not use some config values like PORT)
    """
    log.debug("-> Configuration")
    if proxid:
        cli = fake_cli_args()
    else:
        cli = command_line_args()
    cli_vars = vars(cli)
    log.debug("CLI Vas: {}".format(cli_vars))
    conf_file_path = ["app.ini", "credentials.ini"]
    if cli_vars.get("config"):
        conf_file_path.append(cli_vars.get("config"))
    log.debug("will read conf files from {}".format(conf_file_path))
    conf_for_proj = cli_vars.get("project", None)
    ini = config_file_args(conf_file_path, conf_for_proj)
    log.debug("Config file args: {}".format(ini))

    for var_lower in ini:
        var_upper = var_lower.upper()
        log.debug("Var {}".format(var_upper))
        if var_upper in cli_vars and cli_vars[var_upper]:
            log.debug("Overide by cli val '{}'".format(cli_vars[vars_upper]))
        else:
            log.debug("storing in cli")
            cli_vars[var_upper] = ini[var_upper]
    imply_types(cli_vars)
    return cli
