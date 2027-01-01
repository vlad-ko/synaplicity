// Compile the Rust core. Needs only rustc.
import {execFileSync} from 'node:child_process';
execFileSync('rustc',['--edition=2021','-O','-C','panic=abort','--crate-type=cdylib','-C','link-arg=-Wl,--allow-shlib-undefined','-o','core.node','core.rs'],{stdio:'inherit',cwd:import.meta.dirname}); console.log('built core.node');
